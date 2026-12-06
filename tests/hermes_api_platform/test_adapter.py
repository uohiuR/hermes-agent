import json

import httpx
import pytest
from fastapi.testclient import TestClient

from hermes_api_platform.adapter import AdapterConfig, create_app


URL = "https://provider.example/v1/chat/completions"
HEADERS = {"Authorization": "Bearer internal-secret"}
BODY = {"model": "test-model", "messages": [{"role": "user", "content": "hello"}]}
CALL = {"id": "call_123", "type": "function", "function": {"name": "lookup", "arguments": '{"x": 1}'}}


def completion(message, finish="stop"):
    return {"id": "chat-1", "object": "chat.completion", "created": 1, "model": "test-model",
            "choices": [{"index": 0, "message": message, "finish_reason": finish}]}


def client(handler):
    config = AdapterConfig(URL, "upstream-secret", "internal-secret")
    return TestClient(create_app(config, transport=httpx.MockTransport(handler)))


def test_tool_round_trip_and_authentication():
    seen = []

    def upstream(request):
        seen.append(json.loads(request.content))
        assert str(request.url) == URL
        assert request.headers["authorization"] == "Bearer upstream-secret"
        if len(seen) == 1:
            return httpx.Response(200, json=completion({"role": "assistant", "content": None, "tool_calls": [CALL]}, "tool_calls"))
        return httpx.Response(200, json=completion({"role": "assistant", "content": "done"}))

    with client(upstream) as api:
        assert api.post("/v1/chat/completions", json=BODY).status_code == 401
        first = api.post("/v1/chat/completions", json={**BODY, "tools": [{"type": "function", "function": {"name": "lookup", "parameters": {"type": "object"}}}]}, headers=HEADERS)
        assert first.status_code == 200
        message = first.json()["choices"][0]["message"]
        assert message["tool_calls"] == [CALL]
        history = BODY["messages"] + [message, {"role": "tool", "tool_call_id": "call_123", "content": "result"}]
        second = api.post("/v1/chat/completions", json={**BODY, "messages": history}, headers=HEADERS)
        assert second.json()["choices"][0]["message"]["content"] == "done"
        assert seen[1]["messages"] == history


@pytest.mark.parametrize("url", ["http://remote.example/v1", "https://user:pass@example.com/v1", "https://example.com/v1?key=secret", "file:///tmp/x"])
def test_untrusted_config_rejected(url):
    with pytest.raises(ValueError):
        AdapterConfig(url, "key", "internal")


def test_request_validation_and_no_upstream_contact():
    def upstream(request):
        raise AssertionError("unexpected upstream request")

    with client(upstream) as api:
        assert api.post("/v1/chat/completions", content="{", headers=HEADERS).status_code == 400
        assert api.post("/v1/chat/completions", json={}, headers=HEADERS).status_code == 400
        assert api.post("/v1/chat/completions", json={**BODY, "stream": True}, headers=HEADERS).status_code == 400


@pytest.mark.parametrize("response,status", [
    (httpx.Response(429, text="upstream-secret"), 429),
    (httpx.Response(401, text="upstream-secret"), 502),
    (httpx.Response(302, headers={"Location": "https://other.example/"}), 502),
    (httpx.Response(200, text="not json"), 502),
    (httpx.Response(200, json={"choices": []}), 502),
    (httpx.Response(200, json=completion({"role": "assistant", "tool_calls": [{"id": "missing-function"}]}, "tool_calls")), 502),
])
def test_upstream_errors_are_sanitized(response, status):
    with client(lambda request: response) as api:
        result = api.post("/v1/chat/completions", json=BODY, headers=HEADERS)
        assert result.status_code == status
        assert "upstream-secret" not in result.text


@pytest.mark.parametrize("error,status", [(httpx.ReadTimeout("secret"), 504), (httpx.ConnectError("secret"), 502)])
def test_transport_errors_are_sanitized(error, status):
    def upstream(request):
        raise error

    with client(upstream) as api:
        result = api.post("/v1/chat/completions", json=BODY, headers=HEADERS)
        assert result.status_code == status
        assert "secret" not in result.text