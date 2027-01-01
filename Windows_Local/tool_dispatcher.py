from tool_schemas import FUNCTIONS, TOOLS


def arguments(channel, name, args):
    group = FUNCTIONS if channel == "Live" else TOOLS
    schema = next((s for s in group if s["name"] == name), None)
    if schema is None or not isinstance(args, dict):
        raise ValueError("無效的工具呼叫。")
    keys = schema.get("parameters", {}).get("required", [])
    if set(args) != set(keys) or any(
        not isinstance(args[k], str) or len(args[k]) > 1000 for k in keys
    ):
        raise ValueError("工具參數不完整，請重新描述。")
    return args
