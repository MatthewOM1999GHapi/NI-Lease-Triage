import pytest

from valuer.ai import AIError, classify_error, friendly_error, with_model_fallback


class FakeAPIError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


@pytest.mark.parametrize("err,kind", [
    (FakeAPIError(400, "API key not valid. Please pass a valid API key."), "auth"),
    (FakeAPIError(403, "PERMISSION_DENIED"), "auth"),
    (FakeAPIError(404, "models/gemini-x is not found for API version v1beta"), "retry"),
    (FakeAPIError(429, "RESOURCE_EXHAUSTED"), "retry"),
    (FakeAPIError(503, "The model is overloaded. Please try again later."), "retry"),
    (ConnectionError("Failed to establish a new connection"), "network"),
    (ValueError("Expecting value: line 1 column 1 (char 0)"), "format"),
    (RuntimeError("boom"), "other"),
])
def test_classify_error(err, kind):
    assert classify_error(err) == kind
    assert "Traceback" not in friendly_error(err)


def test_fallback_moves_on_only_for_missing_or_overloaded_models():
    calls = []

    def fn(model):
        calls.append(model)
        if model == "m1":
            raise FakeAPIError(404, "model not found")
        if model == "m2":
            raise FakeAPIError(503, "overloaded")
        return "ok"

    assert with_model_fallback(fn, ["m1", "m2", "m3"]) == ("ok", "m3")
    assert calls == ["m1", "m2", "m3"]


def test_fallback_stops_immediately_on_auth_error():
    calls = []

    def fn(model):
        calls.append(model)
        raise FakeAPIError(400, "API key not valid")

    with pytest.raises(AIError) as e:
        with_model_fallback(fn, ["m1", "m2", "m3"])
    assert calls == ["m1"]
    assert "API key" in str(e.value)


def test_fallback_exhausted_gives_friendly_message():
    def fn(model):
        raise FakeAPIError(503, "overloaded")

    with pytest.raises(AIError) as e:
        with_model_fallback(fn, ["m1", "m2"])
    assert "busy" in str(e.value) or "unavailable" in str(e.value)
