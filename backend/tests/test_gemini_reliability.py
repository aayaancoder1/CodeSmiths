"""Bounded retries and trustworthy usage data at the model boundary."""

import io
import json
from urllib.error import HTTPError
from unittest.mock import patch

import pytest

from app.services.grounded_answer import ModelUnavailable, _call_gemini


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def _response(usage=None):
    body = {"candidates": [{"content": {"parts": [{"text": json.dumps({"answer": "A", "citations": []})}]}}]}
    if usage is not None:
        body["usageMetadata"] = usage
    return Response(json.dumps(body).encode())


def _error(status):
    return HTTPError("https://example.invalid", status, "test", {}, None)


def test_transient_failure_retries_once_and_records_usage():
    with patch("app.services.grounded_answer.urlopen", side_effect=[_error(503), _response({
        "promptTokenCount": 12, "candidatesTokenCount": 8, "totalTokenCount": 20,
    })]) as call, patch("app.services.grounded_answer.sleep") as pause:
        result = _call_gemini("question", "test-key")
    assert call.call_count == 2
    pause.assert_called_once_with(0.5)
    assert result["_attempts"] == 2
    assert result["_usage"] == {"prompt_tokens": 12, "output_tokens": 8, "thinking_tokens": None, "total_tokens": 20}


@pytest.mark.parametrize("status,expected_calls", [(401, 1), (429, 2)])
def test_failure_is_bounded_and_redacted(status, expected_calls):
    with patch("app.services.grounded_answer.urlopen", side_effect=_error(status)) as call, patch("app.services.grounded_answer.sleep"):
        with pytest.raises(ModelUnavailable, match="temporarily unavailable") as exc:
            _call_gemini("question", "test-key")
    assert call.call_count == expected_calls
    assert "test-key" not in str(exc.value)


def test_untrusted_usage_is_not_reported_as_measured():
    with patch("app.services.grounded_answer.urlopen", return_value=_response({
        "promptTokenCount": True, "candidatesTokenCount": -1, "totalTokenCount": "200",
    })):
        result = _call_gemini("question", "test-key")
    assert all(value is None for value in result["_usage"].values())
