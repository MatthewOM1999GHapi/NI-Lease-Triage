"""Gemini error handling: friendly messages and a model fallback that only retries on
model-not-found or overload errors (never on auth / invalid-key errors)."""
import json
import re


class AIError(Exception):
    """An AI step failed; the message is already user-friendly."""


_AUTH = r"api[ _-]?key|unauthenticated|permission[ _]denied|invalid[ _]argument.*key|not authori[sz]ed|forbidden|credential"
_RETRY = r"\b404\b|not[ _]found|unsupported model|\b429\b|\b50[0234]\b|resource[ _]exhausted|unavailable|overloaded|try again later|quota"
_NETWORK = r"connect|network|name resolution|timed? ?out|ssl|proxy"


def classify_error(e) -> str:
    code = getattr(e, "code", None) or getattr(e, "status_code", None)
    msg = f"{type(e).__name__} {code or ''} {e}".lower()
    if code in (401, 403) or re.search(_AUTH, msg):
        return "auth"
    if code in (404, 429, 500, 502, 503, 504) or re.search(_RETRY, msg):
        return "retry"
    if re.search(_NETWORK, msg):
        return "network"
    if isinstance(e, (json.JSONDecodeError, ValueError)):
        return "format"
    return "other"


def friendly_error(e) -> str:
    return {
        "auth": "Gemini rejected the API key (missing, invalid or without permission). Check the key in the sidebar — "
                "other models were not tried.",
        "retry": "The Gemini models are unavailable or busy right now. Try again in a minute, or switch to offline mode.",
        "network": "Couldn't reach Gemini over the network. Check the connection, or switch to offline mode.",
        "format": "Gemini answered in an unexpected format, so nothing was loaded. Try again, or use the offline format.",
    }.get(classify_error(e), f"The AI step failed unexpectedly ({type(e).__name__}). Offline features still work.")


def with_model_fallback(fn, models):
    """Try each model; fall back ONLY on model-not-found / overload errors. Auth and other errors stop at once."""
    last = None
    for model in models:
        try:
            return fn(model), model
        except Exception as e:  # noqa: BLE001 — classified below
            if classify_error(e) == "retry":
                last = e
                continue
            raise AIError(friendly_error(e)) from e
    raise AIError(friendly_error(last))
