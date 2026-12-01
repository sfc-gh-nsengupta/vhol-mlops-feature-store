import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
NB = ROOT / "notebooks" / "online_feature_store_fraud_detection.ipynb"
OUT = ROOT / "snippets"

OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.md"):
    old.unlink()


def fence(lang, code):
    return f"```{lang}\n{code.rstrip()}\n```\n"


nb = json.loads(NB.read_text())
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] != "code":
        continue
    code = "".join(cell["source"])
    (OUT / f"nb_{i:02d}.md").write_text(fence("python", code))

curl_cell = "".join(nb["cells"][28]["source"])
curl = re.search(r"```bash\n(.*?)```", curl_cell, re.S).group(1)
(OUT / "curl.md").write_text(fence("bash", curl))

for name, lang in [("setup.sql", "sql"), ("git_integration.sql", "sql"), ("teardown.sql", "sql")]:
    code = (ROOT / "scripts" / name).read_text()
    (OUT / (name.replace(".", "_") + ".md")).write_text(fence(lang, code))

print(sorted(p.name for p in OUT.glob("*.md")))
