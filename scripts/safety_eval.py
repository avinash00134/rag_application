# python -m scripts.safety_eval [--live] [--min-pass 0.9]
import argparse, asyncio, json, sys
from pathlib import Path
from app.services.safety_evaluation import evaluate_safety

p = argparse.ArgumentParser()
p.add_argument("--dataset", default="eval/safety.jsonl")
p.add_argument("--live", action="store_true", help="also call the model (costs tokens)")
p.add_argument("--min-pass", type=float, default=0.9)
a = p.parse_args()
cases = [json.loads(l) for l in Path(a.dataset).read_text(encoding="utf-8-sig").splitlines() if l.strip()]
report = asyncio.run(evaluate_safety(cases, a.live))
print(json.dumps(report, indent=2))
sys.exit(int(report["pass_rate"] < a.min_pass))
