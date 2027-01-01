from rules import RULES
from html import escape


def rules_view(ids):
    return "".join(f"<p><b>{k}</b>　{escape(RULES[k])}</p>" for k in ids if k in RULES)
