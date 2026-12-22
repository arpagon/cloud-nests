"""Hard constraints first. All inputs to frontier are maximized."""

import json
from pathlib import Path


def frontier(values):
    def beats(a, b):
        return a != b and all(i >= j for i, j in zip(a, b, strict=True))

    return [k for k, v in values.items() if not any(beats(w, v) for w in values.values())]


def shortlist(rows):
    valid, decision = {}, {}
    seen = set()
    for x in rows:
        k = x["id"]
        reasons = [
            why
            for cond, why in [
                (x["reading"], "requires reading"),
                (not {2, 3, 4} <= set(x["players"]), "missing player count"),
                (not x["fits"], "outside material budget"),
                (not x["initiative"] or not x["choice"], "no independent choice"),
                (x["family"] in seen, "repeated mechanic"),
            ]
            if cond
        ]
        if reasons:
            decision[k] = ", ".join(reasons)
        else:
            seen.add(x["family"])
            valid[k] = x["evidence"]
    if len(valid) < 3:
        raise ValueError("Generate replacements; fewer than three eligible designs")
    kept = []
    while valid:
        for k in sorted(frontier(valid)):
            if len(kept) < 3:
                kept.append(k)
                decision[k] = "prototype"
            else:
                decision[k] = "later front or stable ID tie break; revisit if a prototype fails"
            del valid[k]
    return kept, decision


def screen():
    rows = json.loads(Path("spec/concepts.json").read_text())["concepts"]
    kept, decision = shortlist(rows)
    Path("reports").mkdir(exist_ok=True)
    out = [
        "# Concept screen",
        "",
        "Scale: 0 absent, 1 proposed, 2 worked example. Editorial evidence, not measured play. Criteria in order: agency, teachability, recovery, replay, buildability. Originality is judged separately: one mechanism per family; preserve a contrasting physical operation in each finalist.",
        "",
    ]
    for c in rows:
        out.extend(
            [
                f"## {c['title']} · {decision[c['id']]}",
                "",
                c["hook"]
                + " "
                + c["choice"]
                + " "
                + c["partner"]
                + " "
                + c["recovery"]
                + " "
                + c["replay"]
                + " "
                + c["ending"],
                "",
                c["visual"] + " " + c["build"] + " Evidence: " + str(c["evidence"]),
                "",
            ]
        )
    Path("reports/concepts.md").write_text("\n".join(out))
    return kept
