import difflib
from pathlib import Path
HERE = Path(__file__).parent
src = (HERE / "c2_registry.py").read_text(encoding="utf-8").split("out = {\"readme_register\"")[0]
ns = {"__file__": str(HERE / "c2_registry.py")}
exec(src, ns)
reg, row_hits, norm = ns["reg"], ns["row_hits"], ns["norm"]
import sys
targets = sys.argv[1:]
for i in targets:
    for rel, cells in row_hits.get(i, []):
        rt = norm(reg[i]["text"])
        best = max(cells, key=lambda c: difflib.SequenceMatcher(None, norm(c), rt).ratio())
        if norm(best) == rt: continue
        print(f"--- {i} {rel}")
        print("REG:", reg[i]["text"])
        print("ROW:", best)
        sm = difflib.SequenceMatcher(None, rt, norm(best))
        ops = [(t, rt[a1:a2], norm(best)[b1:b2]) for t,a1,a2,b1,b2 in sm.get_opcodes() if t!='equal']
        print("DIFF:", ops[:6])
