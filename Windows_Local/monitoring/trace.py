from config import KEY
from zh_tw import fields
import re


def redact(obj):
    if isinstance(obj, dict):
        return {
            k: redact(v)
            for k, v in obj.items()
            if k.lower()
            not in (
                "key",
                "api_key",
                "token",
                "authorization",
                "inlinedata",
                "pic",
                "audio",
                "raw",
            )
        }
    if isinstance(obj, list):
        return [redact(x) for x in obj]
    if isinstance(obj, str):
        if KEY:
            obj = obj.replace(KEY, "[隱藏]")
        return re.sub(
            r"(?:AIza|AQ\.)[\w-]{20,}|[\w.+-]+@[\w.-]+|09\d{8}", "[隱藏]", obj
        )[:700]
    return obj


def note(s, name, result, **meta):
    item = redact(dict(tool=name, result=fields(result), **meta))
    s.setdefault("trace", []).append(item)
    s["trace"] = s["trace"][-10:]
