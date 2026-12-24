"""Seeded synthetic data for candidates, jobs and application outcomes.

All randomness goes through Random.random(), the one method Python guarantees
to reproduce across versions for a given seed. No wall-clock time is used.
"""
from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SEED = 42
N_CANDIDATES, N_JOBS, N_OUTCOMES = 300, 60, 1200
START = datetime(2026, 1, 1, tzinfo=timezone.utc)
END = datetime(2026, 7, 1, tzinfo=timezone.utc)  # exclusive: 6 months

SKILLS = {
    "Python": ["python", "Python ", "PYTHON", "Python3"],
    "JavaScript": ["javascript", "JS", "Javascript"],
    "Node.js": ["NodeJS", "node", "Node JS"],
    "React": ["ReactJS", "react.js", " react"],
    "SQL": ["sql", "Sql "],
    "PostgreSQL": ["Postgres", "postgresql"],
    "Machine Learning": ["ML", "machine learning"],
    "scikit-learn": ["sklearn", "Scikit Learn"],
    "Docker": ["docker", "DOCKER "],
    "Kubernetes": ["k8s", "kubernetes"],
    "AWS": ["aws", "Amazon Web Services"],
    "FastAPI": ["fastapi", "Fast API"],
    "Java": ["java", "JAVA"],
    "Git": ["git", "GIT "],
}
NAMES = list(SKILLS)
CITIES = ["Bengaluru", "Hyderabad", "Pune", "Chennai", "Delhi", "Mumbai"]
TITLES = ["Backend Engineer", "Frontend Engineer", "Data Analyst",
          "ML Engineer", "DevOps Engineer", "Full Stack Developer"]


def _int(rng: random.Random, lo: int, hi: int) -> int:
    """Integer in [lo, hi]."""
    return lo + int(rng.random() * (hi - lo + 1))


def _pick(rng: random.Random, items: list):
    return items[_int(rng, 0, len(items) - 1)]


def _sample(rng: random.Random, items: list, k: int) -> list:
    pool = list(items)
    return [pool.pop(_int(rng, 0, len(pool) - 1)) for _ in range(k)]


def _iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _between(rng: random.Random, lo: datetime, hi: datetime) -> datetime:
    return lo + timedelta(seconds=int(rng.random() * (hi - lo).total_seconds()))


def generate_dataset(seed: int = SEED) -> dict[str, list[dict]]:
    rng = random.Random(seed)
    candidates, true_skills = [], {}
    for i in range(1, N_CANDIDATES + 1):
        cid = f"C{i:04d}"
        fresh = rng.random() < 0.2
        years = 0 if fresh else _int(rng, 1, 15)
        sparse = rng.random() < (0.5 if fresh else 0.08)
        skills = _sample(rng, NAMES, _int(rng, 0, 2) if sparse else _int(rng, 3, 8))
        raw = [_pick(rng, SKILLS[s]) if rng.random() < 0.45 else s for s in skills]
        city = _pick(rng, CITIES)
        if not raw:
            text = "Fresh graduate seeking a first role." if fresh else "Open to work."
        elif sparse:
            text = f"Skills: {', '.join(raw)}"
        else:
            intro = "Recent graduate." if fresh else f"{years} years of experience."
            text = f"{intro} Worked with {', '.join(raw)}."
        true_skills[cid] = set(skills)
        candidates.append({"candidate_id": cid, "city": city, "years_exp": years,
                           "raw_skills": raw, "resume_text": text})

    jobs, created, true_required = [], {}, {}
    for i in range(1, N_JOBS + 1):
        jid = f"J{i:03d}"
        chosen = _sample(rng, NAMES, _int(rng, 4, 7))
        n_req = _int(rng, 2, 4)
        created[jid] = _between(rng, START, END - timedelta(days=14))
        true_required[jid] = chosen[:n_req]
        jobs.append({"job_id": jid, "title": _pick(rng, TITLES),
                     "required_skills": chosen[:n_req],
                     "preferred_skills": chosen[n_req:],
                     "created_at": _iso(created[jid])})

    outcomes, seen = [], set()
    while len(outcomes) < N_OUTCOMES:
        cand = _pick(rng, candidates)
        cid, jid = cand["candidate_id"], _pick(rng, jobs)["job_id"]
        if (cid, jid) in seen:
            continue
        seen.add((cid, jid))
        required = true_required[jid]
        overlap = sum(s in true_skills[cid] for s in required) / len(required)
        # Depends on skills and experience only, never on city.
        chance = 0.05 + 0.60 * overlap + 0.01 * min(cand["years_exp"], 10)
        outcomes.append({"candidate_id": cid, "job_id": jid,
                         "applied_at": _iso(_between(rng, created[jid], END)),
                         "shortlisted": int(rng.random() < chance)})
    outcomes.sort(key=lambda o: (o["applied_at"], o["candidate_id"], o["job_id"]))
    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write(data: dict[str, list[dict]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in data.items():
        body = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
        # write_bytes keeps LF line endings on Windows too.
        (out_dir / f"{name}.jsonl").write_bytes(body.encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--out", type=Path, default=Path("data/synthetic"))
    args = parser.parse_args()
    data = generate_dataset(args.seed)
    write(data, args.out)
    for name, rows in data.items():
        print(f"{name}: {len(rows)}")
    print(f"shortlisted: {sum(o['shortlisted'] for o in data['outcomes'])}")


if __name__ == "__main__":
    main()
