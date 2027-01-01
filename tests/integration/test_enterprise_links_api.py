from __future__ import annotations

from typing import Any

import pytest

from tests.support.auth import create_user


@pytest.mark.asyncio
async def test_enterprise_links_are_shared_and_admin_write_only(env: Any) -> None:
    client, _server, admin_auth = env
    user_auth = await create_user(client, admin_auth, username="enterprise-user")

    initial = await client.get("/api/settings/enterprise-links", headers=user_auth)
    assert initial.status_code == 200
    assert initial.json() == {"knowledge_base_url": "", "model_billing_url": ""}

    saved = await client.put(
        "/api/settings/enterprise-links",
        headers=admin_auth,
        json={
            "knowledge_base_url": " https://rz-wk-test.hengjiuying.com/ ",
            "model_billing_url": "https://rz-ltlm-test.hengjiuying.com/",
        },
    )
    assert saved.status_code == 200
    assert saved.json() == {
        "knowledge_base_url": "https://rz-wk-test.hengjiuying.com/",
        "model_billing_url": "https://rz-ltlm-test.hengjiuying.com/",
    }

    shared = await client.get("/api/settings/enterprise-links", headers=user_auth)
    assert shared.json() == saved.json()

    denied = await client.put(
        "/api/settings/enterprise-links",
        headers=user_auth,
        json={"knowledge_base_url": "", "model_billing_url": ""},
    )
    assert denied.status_code == 403

    invalid = await client.put(
        "/api/settings/enterprise-links",
        headers=admin_auth,
        json={"knowledge_base_url": "javascript:alert(1)", "model_billing_url": ""},
    )
    assert invalid.status_code == 422

    cleared = await client.put(
        "/api/settings/enterprise-links",
        headers=admin_auth,
        json={"knowledge_base_url": "", "model_billing_url": ""},
    )
    assert cleared.status_code == 200
    assert cleared.json() == {"knowledge_base_url": "", "model_billing_url": ""}
