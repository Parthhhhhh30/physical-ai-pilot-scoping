import collections
import json
import tempfile
from pathlib import Path
import run

p=Path(__file__).resolve().parent
e=p/"evidence"
s,o,m=(json.loads((e/(n+".json")).read_text()) for n in ("schedule","observations","manifest"))
run.check_source_hashes(m,json.loads((p/"expected_source_hashes.json").read_text()))
assert len(s)==len(o)==28
assert [x["id"] for x in s]==[f"T{i:02}" for i in range(1,29)]
assert sum(x["calibration"] for x in s)==4
held=[x for x in s if not x["calibration"]]
assert len({x["episode"] for x in held})==12
assert all(v==1 for v in collections.Counter((x["episode"],x["mode"]) for x in held).values())
for length in (400,500):
    assert collections.Counter(x["mode"] for x in held[:12] if x["frames"]==length)=={"A":3,"B":3}
with tempfile.TemporaryDirectory() as d:
    run.analyse(s,o,Path(d))
    for name in ("trial_results.csv","decision_brief.md"):
        assert (Path(d)/name).read_bytes()==(e/name).read_bytes(),name
print("PASS: source manifest, 28 observations, paired schedule and exact report reproduction.")
