"""Convert natural-language fields, leaving IDs, keys and media paths alone."""

from opencc import OpenCC
import re

_converter = OpenCC("s2tw")


def tw(text):
    if not isinstance(text, str) or not re.search(r"[一-鿿]", text):
        return text
    return _converter.convert(text)


def fields(value):
    if isinstance(value, list):
        return [fields(v) for v in value]
    if isinstance(value, dict):
        return {k: fields(v) for k, v in value.items()}
    return tw(value)
