"""Build data/variants from the scenario modules.

    python data/variants/generator/build.py

Writes claims/*.txt, ground_truth.json, split.json. Calls no network service and no model.
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import common  # noqa: E402
import general  # noqa: E402
import home_sa  # noqa: E402
import motor  # noqa: E402
from common import BASES, OUT, SEED, VARIANTS  # noqa: E402

ORDER = ["001", "002", "003", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]


def table(rows: list[list], header: list[str]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def write_readme(by_scn: dict[str, list[dict]]) -> None:
    kinds = list(common.KINDS)
    used = [k for k in kinds if any(v["entry"]["variant_kind"] == k for v in VARIANTS)]
    rows = []
    for s in ORDER:
        g = by_scn[s]
        rows.append([f"{s} ({BASES[s]['key'].split('/')[-1][:-4]})", len(g)] + [sum(1 for v in g if v["entry"]["variant_kind"] == k) or "" for k in used]
                    + [sum(1 for v in g if v["entry"]["answer_changed"]), sum(1 for v in g if v["entry"]["split"] == "heldout")])
    tot = ["**total**", len(VARIANTS)] + [sum(1 for v in VARIANTS if v["entry"]["variant_kind"] == k) for k in used] \
        + [sum(1 for v in VARIANTS if v["entry"]["answer_changed"]), sum(1 for v in VARIANTS if v["entry"]["split"] == "heldout")]
    t1 = table(rows + [tot], ["scenario", "n"] + used + ["answer changed", "heldout"])
    vrows = []
    for s in ORDER:
        c = Counter(v["entry"]["expected_verdict"] for v in by_scn[s])
        vrows.append([s, c["LIKELY COVERED"] or "", c["NEEDS REVIEW"] or "", c["LIKELY NOT COVERED"] or "",
                      sum(1 for v in by_scn[s] if v["entry"].get("partial")) or ""])
    cv = Counter(v["entry"]["expected_verdict"] for v in VARIANTS)
    vrows.append(["**total**", cv["LIKELY COVERED"], cv["NEEDS REVIEW"], cv["LIKELY NOT COVERED"], sum(1 for v in VARIANTS if v["entry"].get("partial"))])
    t2 = table(vrows, ["scenario", "LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED", "partial settlement"])
    held = [v for v in VARIANTS if v["entry"]["split"] == "heldout"]
    hc = sum(1 for v in held if v["entry"]["answer_changed"])
    kdesc = "\n".join(f"- `{k}`: {common.KINDS[k]}" for k in used)
    text = (README_TEMPLATE
            .replace("{{N}}", str(len(VARIANTS))).replace("{{TABLE_KINDS}}", t1).replace("{{TABLE_VERDICTS}}", t2)
            .replace("{{KIND_LIST}}", kdesc).replace("{{SEED}}", str(SEED))
            .replace("{{NHELD}}", str(len(held))).replace("{{NDEV}}", str(len(VARIANTS) - len(held)))
            .replace("{{HELD_CHANGED}}", str(hc)).replace("{{HELD_SAME}}", str(len(held) - hc))
            .replace("{{N_CHANGED}}", str(sum(1 for v in VARIANTS if v["entry"]["answer_changed"])))
            .replace("{{N_ATT}}", str(sum(1 for v in VARIANTS if "\n--- " in v["text"]))))
    (OUT / "README.md").write_text(text, encoding="utf-8", newline="\n")


README_TEMPLATE = (Path(__file__).resolve().parent / "README.template.md").read_text(encoding="utf-8")


def main() -> None:
    general.s001(); general.s002(); general.s003(); general.s1(); general.s2()
    motor.s3(); home_sa.s4(); motor.s5(); home_sa.s6(); motor.s7(); home_sa.s8(); motor.s9(); home_sa.s10()

    VARIANTS.sort(key=lambda v: (ORDER.index(v["scn"]), v["file"]))

    # split: stratified by base scenario, fixed seed, about a third heldout
    rng = random.Random(SEED)
    by_scn: dict[str, list[dict]] = defaultdict(list)
    for v in VARIANTS:
        by_scn[v["scn"]].append(v)
    for scn in ORDER:
        group = by_scn[scn]
        k = round(len(group) / 3)
        held = {v["file"] for v in rng.sample(group, k)}
        for v in group:
            v["entry"]["split"] = "heldout" if v["file"] in held else "dev"

    claims_dir = OUT / "claims"
    claims_dir.mkdir(parents=True, exist_ok=True)
    for old in claims_dir.glob("*.txt"):
        old.unlink()
    gt = {}
    for v in VARIANTS:
        (claims_dir / v["file"]).write_text(v["text"], encoding="utf-8", newline="\n")
        gt["variants/" + v["file"]] = v["entry"]
    (OUT / "ground_truth.json").write_text(json.dumps(gt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "split.json").write_text(json.dumps({
        "seed": SEED,
        "method": "random.Random(seed); scenarios in the order listed; per scenario rng.sample(files sorted by name, round(n/3)) are heldout",
        "heldout": [k for k, e in gt.items() if e["split"] == "heldout"],
        "dev": [k for k, e in gt.items() if e["split"] == "dev"],
    }, indent=2) + "\n", encoding="utf-8")

    # ----- summary
    write_readme(by_scn)
    print(f"variants: {len(VARIANTS)}")
    for title, key in (("by scenario", lambda v: v["scn"]), ("by kind", lambda v: v["entry"]["variant_kind"]),
                       ("by verdict", lambda v: v["entry"]["expected_verdict"]),
                       ("answer_changed", lambda v: v["entry"]["answer_changed"]), ("split", lambda v: v["entry"]["split"])):
        c = Counter(key(v) for v in VARIANTS)
        print(f"{title}: " + ", ".join(f"{k}={c[k]}" for k in (ORDER if key(VARIANTS[0]) in ORDER else sorted(c, key=str))))
    print("heldout by scenario: " + ", ".join(f"{s}={sum(1 for v in by_scn[s] if v['entry']['split'] == 'heldout')}/{len(by_scn[s])}" for s in ORDER))


if __name__ == "__main__":
    main()
