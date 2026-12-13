import pytest
from langchain.agents.middleware import ModelRequest
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from octop.infra.agents.middleware import reasoning


@pytest.mark.parametrize("system", [None, SystemMessage(content="Answer in English.")])
def test_visible_reasoning_is_chinese_without_overrides(monkeypatch, system) -> None:
    monkeypatch.setattr(reasoning, "get_config", lambda: {"configurable": {}})
    model = ChatOpenAI(model="reasoner", api_key="test")
    message = HumanMessage(content="Explain this code")
    request = ModelRequest(model=model, messages=[message], system_message=system)

    configured = reasoning._configured_request(request)

    assert configured.model is model
    assert configured.messages == [message]
    note = reasoning.tr("reasoning.visible_language_instruction", "zh")
    assert "简体中文" in note
    assert "融智" in note
    assert "工具调用前后" in note
    assert "旧产品称呼" in note
    assert configured.system_message is not None
    assert configured.system_message.content_blocks[-1]["text"] == note
    if system is not None:
        assert configured.system_message.content_blocks[0]["text"] == "Answer in English."
        assert system.content == "Answer in English."
    repeated = reasoning._configured_request(configured)
    assert repeated.system_message.content_blocks == configured.system_message.content_blocks


@pytest.mark.asyncio
async def test_async_model_handler_receives_chinese_reasoning_policy(monkeypatch) -> None:
    monkeypatch.setattr(reasoning, "get_config", lambda: {"configurable": {}})
    request = ModelRequest(model=ChatOpenAI(model="reasoner", api_key="test"), messages=[])
    captured = []

    async def handler(configured):
        captured.append(configured)
        return "response"

    result = await reasoning.ReasoningRequestMiddleware().awrap_model_call(request, handler)
    assert result == "response"
    assert "简体中文" in captured[0].system_message.text


def test_reasoning_middleware_updates_openai_field_and_extra_body(monkeypatch) -> None:
    monkeypatch.setattr(
        reasoning,
        "get_config",
        lambda: {
            "configurable": {
                reasoning.CONFIG_KEY: {
                    "model_fields": {"reasoning_effort": "high"},
                    "extra_body": {"thinking": {"type": "enabled"}},
                }
            }
        },
    )
    model = ChatOpenAI(model="gpt-5.4", api_key="test")
    request = ModelRequest(model=model, messages=[])

    configured = reasoning._configured_request(request)

    assert configured.model is not model
    assert configured.model.reasoning_effort == "high"
    assert configured.model.extra_body == {"thinking": {"type": "enabled"}}


def test_reasoning_middleware_updates_native_anthropic_fields(monkeypatch) -> None:
    monkeypatch.setattr(
        reasoning,
        "get_config",
        lambda: {
            "configurable": {
                reasoning.CONFIG_KEY: {
                    "model_fields": {
                        "thinking": {"type": "adaptive"},
                        "reasoning_effort": "high",
                    }
                }
            }
        },
    )
    model = ChatAnthropic(model="claude-opus-4-6", api_key="test", max_tokens=1024)
    request = ModelRequest(model=model, messages=[])

    configured = reasoning._configured_request(request)

    assert configured.model.thinking == {"type": "adaptive"}
    assert configured.model.reasoning_effort == "high"
