"""Build and verify both distributions using the project Python environment."""

import ast, base64, io, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
w = root / "Windows_Local"
target = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) > 1
    else root.parent / "SmartFridge_AI_Complete.zip"
)
runtime = sorted(
    p
    for pattern in [
        "*.py",
        "*.js",
        "*.css",
        "requirements.txt",
        "knowledge/*.json",
        "monitoring/*.py",
        "prompts/*.md",
        "tests/*.py",
    ]
    for p in w.glob(pattern)
)
nbfile = root / "Colab/SmartFridge_AI_Full.ipynb"
nb = json.loads(nbfile.read_text(encoding="utf8"))


def payload(source):
    return ast.literal_eval(ast.parse(source).body[0].value)


data = io.BytesIO()
with zipfile.ZipFile(data, "w", 8) as z:
    for p in runtime:
        z.write(p, p.relative_to(w))
    z.write(root / "LICENSE", "LICENSE")
cells = nb["cells"]
cells[0]["source"][0] = "# 小冰 SmartFridge AI · 工具呼叫、規則與食譜檢索\n"
s = "".join(cells[3]["source"])
cells[3]["source"] = s.replace(
    payload(s), base64.b64encode(data.getvalue()).decode()
).splitlines(True)
for c in cells:
    if c["cell_type"] == "code":
        compile("".join(c["source"]), "<colab>", "exec")
        c.update(outputs=[], execution_count=None)
nbfile.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf8")
include = runtime + [w / ".env.example", root / ".gitignore", root / "LICENSE", nbfile]
for pat in [
    "*.md",
    "Windows_Local/*.bat",
    "Windows_Local/*.md",
    "Windows_Local/experiments/*.md",
    "Colab/*.txt",
    "Colab/*.md",
    "scripts/*.py",
    "images/*.png",
    "docs/*.md",
]:
    include.extend(root.glob(pat))
with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    out = t / "bundle.zip"
    with zipfile.ZipFile(out, "w", 8) as z:
        for p in sorted(set(include)):
            assert not p.is_symlink()
            z.write(p, Path("SmartFridge-AI") / p.relative_to(root))
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        z.extractall(t)
    src = t / "SmartFridge-AI"
    win = src / "Windows_Local"
    col = t / "colab"
    s = "".join(
        json.loads((src / nbfile.relative_to(root)).read_text(encoding="utf8"))[
            "cells"
        ][3]["source"]
    )
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(payload(s)))) as z:
        assert z.testzip() is None
        z.extractall(col)
    for p in runtime:
        assert (
            (col / p.relative_to(w)).read_bytes()
            == (win / p.relative_to(w)).read_bytes()
            == p.read_bytes()
        )
    for d in (win, col):
        print("Testing", d.name, flush=True)
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
            cwd=d,
            check=True,
            env=dict(
                os.environ,
                GEMINI_API_KEY="",
                GOOGLE_API_KEY="",
                RUN_LIVE_TEST="0",
                USE_EMBEDDINGS="0",
                PYTHONUTF8="1",
            ),
        )
    target.write_bytes(out.read_bytes())
    print(
        target, target.stat().st_size, "bytes", len(runtime), "matching runtime files"
    )
