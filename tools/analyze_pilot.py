#!/usr/bin/env python3
"""Descriptive analysis of the pilot export (QubitLesson_Pilot_Data_*.zip).

Usage: python3 tools/analyze_pilot.py <path to pilot_YYYYMMDD folder>

Rescores every quiz from the raw quiz logs (last non-empty answer per item),
checks the result against summary.csv, and prints the numbers used in the
paper's Results section: per-participant core scores, lesson time, reading
time, prediction accuracy, and the group summary. Standard library only.
"""
import csv, glob, json, os, statistics as st, sys
from collections import defaultdict

COND = {"1": "C1 laptop", "2": "C2 VR predict", "3": "C3 VR hands-on"}


def kv(s):
    return dict(p.split("=", 1) for p in s.split() if "=" in p)


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main(root):
    items = json.load(open(f"{root}/materials/qiscit_items.json"))["items"]
    key = {i["number"]: (i["answer"], i["stretch"]) for i in items}
    summary = {r["participant"]: r for r in rows(f"{root}/summary.csv")}

    scores = defaultdict(dict)  # p -> phase -> (total, core)
    for f in sorted(glob.glob(f"{root}/raw/quiz/*.csv")):
        rs = rows(f)
        p = os.path.basename(f).split("_")[0]
        phase = kv(next(r for r in rs if r["event"] == "quiz_start")["fields"])["phase"]
        last = {}
        for r in rs:
            if r["event"] == "quiz_answer":
                k = kv(r["fields"])
                if k.get("choice"):
                    last[int(k["item"])] = k["choice"]
        total = sum(last.get(i) == a for i, (a, _) in key.items())
        core = sum(last.get(i) == a for i, (a, s) in key.items() if not s)
        assert str(total) == summary[p][f"{phase}_score"], (p, phase)
        assert str(core) == summary[p][f"{phase}_core"], (p, phase)
        scores[p][phase] = (total, core)

    lesson = {}
    for f in glob.glob(f"{root}/raw/quest/P*.csv") + glob.glob(f"{root}/raw/desktop/P*.csv"):
        rs = rows(f)
        p = os.path.basename(f).split("_")[0]
        boxes = [float(kv(r["fields"])["on_box"]) for r in rs if r["event"] == "box_next"]
        correct = sum(kv(r["fields"]).get("type") == "correct"
                      for r in rs if r["event"] == "feedback_shown")
        lesson[p] = (st.median(boxes), correct)

    print("participant,condition,stratum,pre_core,post_core,gain_core,"
          "lesson_min,median_box_s,predictions_correct_of_4")
    out = []
    for p, s in sorted(summary.items(), key=lambda x: (x[1]["condition"], x[0])):
        pre, post = scores[p]["pre"][1], scores[p]["post"][1]
        box, corr = lesson[p]
        out.append((p, s["condition"], pre, post, post - pre, float(s["lesson_wall_min"])))
        print(f"{p},{COND[s['condition']]},{s['stratum']},{pre},{post},{post - pre:+d},"
              f"{s['lesson_wall_min']},{box:.1f},{corr}")

    def describe(label, sel):
        pre = [r[2] for r in sel]; post = [r[3] for r in sel]; gain = [r[4] for r in sel]
        sd = lambda v: st.stdev(v) if len(v) > 1 else float("nan")
        print(f"{label} (n={len(sel)}): pre M={st.mean(pre):.2f} SD={sd(pre):.2f} | "
              f"post M={st.mean(post):.2f} SD={sd(post):.2f} | gain M={st.mean(gain):+.2f} "
              f"Mdn={st.median(gain):+.1f} range {min(gain):+d}..{max(gain):+d} | "
              f"improved {sum(g > 0 for g in gain)}/{len(gain)}")

    print()
    describe("All", out)
    for c in "123":
        describe(COND[c], [r for r in out if r[1] == c])
    t = [r[5] for r in out]
    print(f"Lesson minutes: Mdn={st.median(t):.1f} range {min(t):.1f}-{max(t):.1f}")


if __name__ == "__main__":
    main(sys.argv[1])
