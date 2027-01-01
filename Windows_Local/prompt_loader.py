from config import ROOT


def load(name):
    return (ROOT / "prompts" / (name + "_prompt.md")).read_text("utf8").strip()
