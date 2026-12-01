"""Run evaluate.py over every sample and write docs/EVAL.md. Fixtures in tests/fixtures are saved copies of the article pages."""
import json, pathlib
from . import evaluate, extract
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = []
for d in sorted((ROOT / "samples").iterdir()):
    sp = json.load(open(d / "screenplay.json"))
    r = evaluate.evaluate(sp, extract.load(str(ROOT / "tests/fixtures" / f"{d.name}.html")))
    rows.append((d.name, r))
    (ROOT / "outputs" / d.name / "eval.json").write_text(json.dumps(r, indent=1))
print(json.dumps(rows[0][1], indent=1)[:1500])
