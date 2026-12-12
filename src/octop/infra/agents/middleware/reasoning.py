"""Apply reasoning parameters and the Rongzhi visible-reasoning language policy."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.messages import SystemMessage
from langgraph.config import get_config

from octop.i18n import tr
from octop.infra.agents.providers.reasoning import model_with_reasoning

CONFIG_KEY = "octop_reasoning_overrides"


def _configured_request(request: ModelRequest[Any]) -> ModelRequest[Any]:
    # Apply even without reasoning overrides: providers can reason by default.
    # Keep this turn-local so saved personas and conversation history stay intact.
    note = tr("reasoning.visible_language_instruction", "zh")
    blocks: list[Any] = (
        list(request.system_message.content_blocks) if request.system_message else []
    )
    if not any(
        isinstance(block, dict) and note in str(block.get("text") or "") for block in blocks
    ):
        blocks.append({"type": "text", "text": note})
        request = request.override(system_message=SystemMessage(content_blocks=blocks))
    configurable = dict(get_config().get("configurable") or {})
    overrides = configurable.get(CONFIG_KEY)
    if not isinstance(overrides, dict) or not overrides:
        return request
    model = model_with_reasoning(request.model, overrides)
    return request if model is request.model else request.override(model=model)


class ReasoningRequestMiddleware(AgentMiddleware[Any, Any]):
    def wrap_model_call(
        self,
        request: ModelRequest[Any],
        handler: Callable[[ModelRequest[Any]], ModelResponse[Any]],
    ) -> ModelResponse[Any]:
        return handler(_configured_request(request))

    async def awrap_model_call(
        self,
        request: ModelRequest[Any],
        handler: Callable[[ModelRequest[Any]], Awaitable[ModelResponse[Any]]],
    ) -> ModelResponse[Any]:
        return await handler(_configured_request(request))


__all__ = ["CONFIG_KEY", "ReasoningRequestMiddleware"]
