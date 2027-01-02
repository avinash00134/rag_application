# python -m scripts.evaluate --email you@example.com --dataset eval/dataset.jsonl
import argparse, asyncio, json, sys, time
from pathlib import Path
from sqlalchemy.ext.asyncio import async_sessionmaker
from app.core import tracing
from app.database import get_engine
from app.repositories.users import UserRepository
from app.services.evaluation_runner import evaluate

async def main() -> int:
    tracing.setup()
    p = argparse.ArgumentParser()
    p.add_argument("--email", required=True)
    p.add_argument("--dataset", default="eval/dataset.jsonl")
    p.add_argument("--k", type=int, default=5, choices=range(1, 21))
    p.add_argument("--domain", default="general")
    p.add_argument("--retrieval-only", action="store_true")
    p.add_argument("--min-recall", type=float, default=0)
    p.add_argument("--min-faithfulness", type=float, default=0)
    a = p.parse_args()
    cases = [json.loads(l) for l in Path(a.dataset).read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    async with async_sessionmaker(get_engine())() as db:
        user = await UserRepository(db).by_email(a.email)
        if not user: sys.exit("No such user")
        report = await evaluate(db, user.id, cases, k=a.k, generate=not a.retrieval_only, domain=a.domain)
    out = Path("eval/reports") / f"{time.strftime('%Y%m%d-%H%M%S')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"retrieval": report["retrieval"], "answers": report["answers"]}, indent=2), f"\nSaved {out}")
    failed = (report["retrieval"]["hybrid"].get("recall") or 0) < a.min_recall
    if a.min_faithfulness: failed |= (report["answers"].get("faithfulness") or 0) < a.min_faithfulness
    return int(failed)

sys.exit(asyncio.run(main()))
