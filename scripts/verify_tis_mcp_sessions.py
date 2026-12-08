"""Loopback-only backend probe using Octop's real tool loader and conversation scopes.

Start with the modified octop-harness source on PYTHONPATH. This creates an
isolated OctopServer, not a clone of the developer's existing application data.
POST /verify runs one fixed read-only TIS query. It does not use an LLM or add a
diagnostic endpoint to the shipped Octop application.
"""

from __future__ import annotations

import argparse
import json
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI

from octop.infra.connectors.custom_mcp import harness_spec_for_server, normalize_server_spec
from octop.infra.server import OctopServer


def business_result(result: Any) -> dict[str, Any]:
    """Read TIS's business status, independently of its outer MCP success flag."""
    if isinstance(result, list):
        result = json.loads(
            "".join(block.get("text", "") for block in result if isinstance(block, dict))
        )
    elif isinstance(result, str):
        result = json.loads(result)
    return dict(result["bizresult"])


def make_app(home: Path) -> FastAPI:
    server = OctopServer(home=home)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> Any:
        await server.start(serve_background=False)
        try:
            yield
        finally:
            await server.stop()

    app = FastAPI(lifespan=lifespan)

    @app.get("/health")
    async def health() -> dict[str, Any]:
        return {"ready": server.app_runtime is not None, "isolated_home": str(home)}

    @app.post("/verify")
    async def verify() -> dict[str, Any]:
        assert server.app_runtime is not None
        manager = server.app_runtime.agent_registry
        sql = (
            "SELECT SUM(gmv_yuan) AS platform_gmv_yuan FROM v_platform_order_day "
            "WHERE dt >= '2026-12-01' AND dt < '2026-12-09'"
        )
        report: dict[str, Any] = {"domain": "hengjiuying_ai", "sql": sql}
        for mode in ("stateless", "persistent"):
            name = f"tis_{mode}"
            spec = harness_spec_for_server(
                normalize_server_spec(
                    name,
                    {
                        "transport": "streamable_http",
                        "url": "http://10.4.34.1:8080/tjs/mcp",
                        "session_mode": mode,
                    },
                )
            )
            tools = await manager._get_or_load_mcp_tools(1, name, spec)
            lookup = {tool.name.removeprefix(f"{name}_"): tool for tool in tools}
            request = {"user": 1, "thread_id": str(uuid.uuid4())}
            with manager._mcp_conversation_scope("local-diagnostic", request):
                context = business_result(
                    await lookup["get_query_context"].ainvoke(
                        {"domain": "hengjiuying_ai", "question": "恒玖迎商城本月GMV是多少"}
                    )
                )
            if context.get("success") is not True:
                raise RuntimeError(f"context creation failed: {context.get('errorCode')}")
            arguments = {
                "domain": "hengjiuying_ai",
                "contextId": context["contextId"],
                "mode": "execute",
                "sql": sql,
            }
            # Separate invocations must still select the same business session.
            with manager._mcp_conversation_scope("local-diagnostic", request):
                query = business_result(await lookup["execute_query"].ainvoke(arguments))
            report[mode] = {
                "contextId": context["contextId"],
                "contextReqId": context["reqId"],
                **{
                    key: query.get(key)
                    for key in ("success", "executed", "stage", "errorCode", "reqId", "data")
                },
            }
            if mode == "persistent":
                other_request = {"user": 1, "thread_id": str(uuid.uuid4())}
                with manager._mcp_conversation_scope("local-diagnostic", other_request):
                    rejected = business_result(await lookup["execute_query"].ainvoke(arguments))
                report["other_conversation"] = {
                    key: rejected.get(key)
                    for key in ("success", "executed", "stage", "errorCode", "reqId")
                }
        report["passed"] = (
            report["stateless"]["errorCode"] == "CONTEXT_UNAVAILABLE"
            and report["persistent"]["success"] is True
            and report["persistent"]["executed"] is True
            and report["other_conversation"]["errorCode"] == "CONTEXT_UNAVAILABLE"
        )
        output = home.parent / "tis-verification.json"
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        await manager._close_mcp_sessions("local-diagnostic")
        return report

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8099)
    args = parser.parse_args()
    home = args.home.resolve()
    home.mkdir(parents=True, exist_ok=True)
    config = home / "config.json"
    if not config.exists():
        config.write_text(
            json.dumps({"database": {"driver": "sqlite", "sqlite_path": "octop.db"}}),
            encoding="utf-8",
        )
    os.environ["OCTOP_HOME"] = str(home)
    os.environ["OCTOP_DATABASE_DRIVER"] = "sqlite"
    uvicorn.run(make_app(home), host="127.0.0.1", port=args.port)
