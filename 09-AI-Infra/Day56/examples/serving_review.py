"""Replay the course's offline serving checks with a real loopback connection."""

import json
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parents[2]
for day in (50, 52, 53, 55):
    sys.path.insert(0, str(PHASE / f"Day{day}" / "examples"))
from block_pool import BlockPool
from batch_timeline import Job, timeline
from prefix_model import PrefixCache
from loopback_demo import server_address
from service_batch import evaluate, measure_request


def review():
    pool = BlockPool(4, 6)
    pool.extend("A", 3)
    pool.extend("B", 5)
    pool.extend("A", 2)

    jobs = [Job("A",0,4), Job("B",0,1), Job("C",1,2)]
    whole = timeline(jobs, 2, continuous=False)
    continuous = timeline(jobs, 2, continuous=True)

    prefix = PrefixCache()
    prefix.remember((2, 5, 8, 9))

    with server_address() as base:
        samples, _ = evaluate(4, 2, lambda: measure_request(base, "fixture", "phase review"))
    successes = [sample for sample in samples if sample.status == "ok"]
    if len(successes) != len(samples):
        raise ValueError("one or more loopback requests failed")
    return {
        "cpu_simulation": {
            "A_position_4": pool.lookup("A", 4),
            "unused_slots": pool.unused_slots(),
            "C_starts_whole_batch": whole["C"][0],
            "C_starts_continuous": continuous["C"][0],
            "reused_prefix_tokens": prefix.match((2,5,4)),
        },
        "synthetic_loopback": {
            "successful_requests": len(successes),
            "synthetic_output_tokens": sum(sample.output_tokens for sample in successes),
            "first_before_completion": all(s.first_ms <= s.total_ms for s in successes),
        },
        "real_engine_validation": "Pending",
    }


if __name__ == "__main__":
    print(json.dumps(review(), indent=2))
