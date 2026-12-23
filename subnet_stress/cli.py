"""CLI: python3 -m subnet_stress.cli report --seed 42 --out reports/"""
import argparse, json, os
from . import scenarios, sweep


def to_md(results):
    lines = ["# Subnet incentive stress-test report", "",
             "Offline Yuma Consensus model (kappa=0.5 clip, bonds EMA, 41/41/18 split).",
             "Seeded and reproducible; numbers are simulation, not chain data.", ""]
    for r in results:
        lines += [f"## {r['scenario']}", ""]
        for k, v in r.items():
            if k in ("scenario", "sweep"):
                continue
            lines.append(f"- {k}: {v:.4f}" if isinstance(v, float) else f"- {k}: {v}")
        if "sweep" in r:
            keys = list(r["sweep"][0].keys())
            lines += ["", "| " + " | ".join(keys) + " |",
                      "|" + "---|" * len(keys)]
            for row in r["sweep"]:
                lines.append("| " + " | ".join(
                    f"{row[k]:.4f}" if isinstance(row[k], float) else str(row[k])
                    for k in keys) + " |")
        lines.append("")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(prog="subnet-stress")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("report", "sweep"):
        r = sub.add_parser(name)
        r.add_argument("--seed", type=int, default=42)
        r.add_argument("--out", default="reports")
    a = p.parse_args()
    fns = scenarios.ALL if a.cmd == "report" else sweep.ALL
    results = [fn(seed=a.seed) for fn in fns]
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"{a.cmd}.json"), "w") as f:
        json.dump(results, f, indent=2)
    md = to_md(results)
    with open(os.path.join(a.out, f"{a.cmd}.md"), "w") as f:
        f.write(md)
    print(md)


if __name__ == "__main__":
    main()
