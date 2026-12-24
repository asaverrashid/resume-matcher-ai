import hashlib
import subprocess
import sys

from matcher.data_gen import END, START, generate_dataset, write

GOLDEN = {
    "candidates": "85bb57477a75a015956e2693e61f34ba0444324a31e28f0d1583596326db1b9e",
    "jobs": "902e6d7f91d9983186c0e8e661d54dea0582bbb11bcdd3cb23021de9d5eeafde",
    "outcomes": "acb46374ef690db58edb63a91fab25aea7e7951a35ad934d53c85bed415235c4",
}


def digests(folder):
    return {n: hashlib.sha256((folder / f"{n}.jsonl").read_bytes()).hexdigest()
            for n in GOLDEN}


def test_separate_processes_match_byte_for_byte(tmp_path):
    for run in ("a", "b"):
        subprocess.run([sys.executable, "-m", "matcher.data_gen", "--seed", "42",
                        "--out", str(tmp_path / run)], check=True)
    assert digests(tmp_path / "a") == digests(tmp_path / "b") == GOLDEN


def test_other_seed_differs(tmp_path):
    write(generate_dataset(7), tmp_path)
    assert digests(tmp_path) != GOLDEN


def test_schema_and_realism():
    data = generate_dataset()
    cands, jobs, outs = data["candidates"], data["jobs"], data["outcomes"]
    assert (len(cands), len(jobs), len(outs)) == (300, 60, 1200)
    assert len({c["candidate_id"] for c in cands}) == 300
    assert len({(o["candidate_id"], o["job_id"]) for o in outs}) == 1200
    created = {j["job_id"]: j["created_at"] for j in jobs}
    low, high = START.strftime("%Y-%m-%d"), END.strftime("%Y-%m-%d")
    for o in outs:
        assert low <= created[o["job_id"]] <= o["applied_at"] < high
        assert o["shortlisted"] in (0, 1)
    raw = {s for c in cands for s in c["raw_skills"]}
    assert {"Python", "Python ", "Node.js", "NodeJS"} <= raw
    assert any(c["years_exp"] == 0 for c in cands)
    assert any(len(c["raw_skills"]) <= 2 for c in cands)


def test_same_seed_gives_identical_data():
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)
    assert run1 == run2
