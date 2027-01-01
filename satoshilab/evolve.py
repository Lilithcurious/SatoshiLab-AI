"""Bounded genetic search and independent holdout benchmarking."""
from dataclasses import asdict
from pathlib import Path
import argparse
import hashlib
import json
import platform
import random
import ssl
import statistics
import time
from .core import Genome, space, implementation, source, validate, reference_double

def corpus(seed, n):
    rng = random.Random(seed)
    return [rng.randbytes(80) for _ in range(n)]

def measure(fn, inputs, repeats):
    # Warmup outside timed region; each call computes an entire double hash.
    fn(inputs[0])
    elapsed = []
    for _ in range(repeats):
        start = time.perf_counter_ns()
        for msg in inputs:
            fn(msg)
        elapsed.append((time.perf_counter_ns()-start)/1e9)
    rates = [len(inputs)/s for s in elapsed]
    return {"median_hashes_per_second": statistics.median(rates),
            "samples_hashes_per_second": rates, "seconds": elapsed}

def mutate(parent, rng):
    fields = list(asdict(parent))
    d = asdict(parent)
    field = rng.choice(fields)
    d[field] = rng.choice([v for v in (1,2,4,8,16,64) if v != d[field]]) if field == "unroll" else not d[field]
    return Genome(**d)

def run(seed=42, population=4, generations=3, batch=24, repeats=3, output="results/run"):
    if not (2 <= population <= 12 and 1 <= generations <= 12 and 4 <= batch <= 256 and 2 <= repeats <= 15):
        raise ValueError("Parameters outside bounded experiment limits")
    rng = random.Random(seed)
    baseline = Genome()
    train = corpus(seed, batch)
    history = []
    seen = {}
    candidates = [baseline] + rng.sample([g for g in space() if g != baseline], population-1)
    for generation in range(generations):
        rng.shuffle(candidates)
        for g in candidates:
            if g in seen:
                continue
            single, double = implementation(g)
            try:
                checks = validate(single, double, seed=seed+1)
            except ValueError as exc:
                history.append({"generation": generation, "genome": asdict(g), "valid": False, "error": str(exc)})
                continue
            timing = measure(double, train, repeats)
            row = {"generation": generation, "genome": asdict(g), "valid": True, "validation_checks": checks, **timing}
            seen[g] = row
            history.append(row)
        if not seen:
            raise RuntimeError("No valid candidate")
        elite = sorted(seen, key=lambda g: seen[g]["median_hashes_per_second"], reverse=True)[:max(1,population//2)]
        candidates = elite[:]
        if generation+1 < generations:
            available = [g for g in space() if g not in seen]
            while len(candidates) < population and available:
                child = mutate(rng.choice(elite), rng)
                if child not in available:
                    child = rng.choice(available)
                candidates.append(child)
                available.remove(child)
    winner = max(seen, key=lambda g: seen[g]["median_hashes_per_second"])
    # Selection never sees these inputs or the independent validation seed.
    single, double = implementation(winner)
    checks = validate(single, double, seed=seed+987654, count=64)
    holdout = corpus(seed+54321, batch*4)
    functions = {"generated_winner":double, "generated_baseline":implementation(baseline)[1], "hashlib":reference_double}
    # Interleave randomized order across rounds to mitigate thermal/load drift.
    samples = {name: [] for name in functions}
    for _ in range(max(7,repeats)):
        order = list(functions)
        rng.shuffle(order)
        for name in order:
            samples[name].append(measure(functions[name],holdout,1)["samples_hashes_per_second"][0])
    summary = {name: {"median_hashes_per_second": statistics.median(rates),
                      "samples_hashes_per_second": rates,
                      "min":min(rates),"max":max(rates)} for name,rates in samples.items()}
    med = summary["generated_winner"]["median_hashes_per_second"]
    report = {
        "schema_version":1, "scope":"offline synthetic 80-byte SHA256d; no mining",
        "environment":{"python":platform.python_version(),"platform":platform.platform(),
             "machine":platform.machine(),"processor":platform.processor(),"openssl":ssl.OPENSSL_VERSION},
        "settings": {"seed":seed,"population":population,"generations":generations,"batch":batch,"repeats":repeats},
        "search_history":history,"winner":asdict(winner),"holdout_validation_checks":checks,
        "holdout":summary,"speedup_vs_generated_baseline":med/summary["generated_baseline"]["median_hashes_per_second"],
        "speedup_vs_hashlib":med/summary["hashlib"]["median_hashes_per_second"],
        "energy_measurement":None,
        "interpretation":"Exploratory local observation, not proof of optimization, cryptographic weakness, or ASIC advantage."
    }
    path=Path(output); path.mkdir(parents=True,exist_ok=True)
    code=source(winner)
    report["winner_source_sha256"]=hashlib.sha256(code.encode()).hexdigest()
    (path/"winner.py").write_text(code,encoding="utf-8")
    (path/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name,default in (("seed",42),("population",4),("generations",3),("batch",24),("repeats",3)):
        p.add_argument("--"+name,type=int,default=default)
    p.add_argument("--output",default="results/run")
    args=p.parse_args()
    r=run(**vars(args))
    print(json.dumps({k:v for k,v in r.items() if k!="search_history"},indent=2))

if __name__=="__main__":
    main()
