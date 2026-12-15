#!/usr/bin/env python3
"""Print the descriptive numbers in the paper's Results section from the
per-participant table (data/all12.csv, written by tools/combine_all12.py).

Usage: python3 tools/describe_all12.py [data/all12.csv]

Same summaries as the end of combine_all12.py, but runs from the committed
table, so it needs no raw pilot export. Standard library only.
"""
import csv, statistics as st, sys

path = sys.argv[1] if len(sys.argv) > 1 else "data/all12.csv"
INT = {"pre", "post", "gain", "pre_tot", "post_tot", "pred", "rem"}
FLT = {"lesson", "box", "premin", "postmin"}
out = []
for r in csv.DictReader(open(path, newline="")):
    out.append({k: int(v) if k in INT else float(v) if k in FLT else v for k, v in r.items()})

for r in sorted(out, key=lambda r: (r["cond"], r["p"])):
    print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})


def d(lbl, s):
    g = [r["gain"] for r in s]
    sd = lambda v: st.stdev(v) if len(v) > 1 else float("nan")
    pre = [r["pre"] for r in s]; post = [r["post"] for r in s]
    print(f"{lbl} n={len(s)} pre {st.mean(pre):.2f}({sd(pre):.2f}) post {st.mean(post):.2f}({sd(post):.2f}) "
          f"gain {st.mean(g):+.2f} sd {sd(g):.2f} mdn {st.median(g):+.1f} range {min(g)}..{max(g)} improved {sum(x > 0 for x in g)}")


d("All", out)
for c in "123": d("C" + c, [r for r in out if r["cond"] == c])
for s_ in ["math_literate", "novice"]: d(s_, [r for r in out if r["strat"] == s_])
t = [r["lesson"] for r in out]; print("lesson mdn", st.median(t), min(t), max(t))
print("pred correct", sum(r["pred"] for r in out), "/", 4 * len(out))
for k in ["premin", "postmin"]:
    v = [r[k] for r in out]; print(k, round(st.median(v), 1), round(min(v), 1), round(max(v), 1))
for c in "123": print("C" + c, "lesson mdn", round(st.median([r["lesson"] for r in out if r["cond"] == c]), 1))
