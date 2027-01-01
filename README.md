# SatoshiLab AI

**An offline, reproducible evolutionary SHA-256 research laboratory.**  
Version 0.1.0 | MIT license

SatoshiLab AI explores *implementation efficiency*, not cryptographic shortcuts. Its first MVP uses bounded genetic search over code templates, inspired by AlphaEvolve and OpenEvolve. It runs entirely locally with Python's standard library, without LLM calls, accounts, paid APIs, pools, wallets or live Bitcoin mining.

> Research status: exploratory prototype. No evidence of a SHA-256 break, nonce prediction, energy savings, or competitive mining performance.

## Quick start

Python 3.11+; no dependencies to install.

```bash
python -m unittest discover -s tests -v
python -m satoshilab.evolve --seed 42 --population 4 --generations 3 --batch 24 --repeats 3 --output results/run
```

The output directory contains `winner.py` (standalone executable implementation with sha256 and sha256d functions) and `report.json` (genomes, generation scores, raw timing samples, holdout comparisons, machine metadata, and source fingerprint). The historical sample is in [results/example/report.json](results/example/report.json).

## Architecture

```mermaid
flowchart TD
  A[Seeded genomes] --> B[Generate trusted SHA-256 code]
  B --> C[Known-answer and differential validation]
  C -->|Pass| D[Timed training corpus]
  C -->|Fail| E[Reject]
  D --> F[Select elites and mutate]
  F --> B
  D --> G[Best training candidate]
  G --> H[Independent holdout tests and benchmark]
  H --> I[Report and standalone source]
```

The finite search space consists of 48 combinations: 6 round-unrolling factors, inline vs function rotations, two equivalent Boolean formulas, and preallocation vs append for message schedule. All candidates execute all 64 SHA-256 rounds per compression block. SHA-256d performs two complete hashes. No search for proof-of-work targets is performed.

Training fitness is median synthetic 80-byte SHA256d calls/s; final measurements are interleaved independently against the default generated implementation and Python's native hashlib. The search is stochastic and the seed reproduces corpus and mutations conditional on observed rankings, not timing or selection outcomes.

## Example results

See [results/example/report.json](results/example/report.json) for the executed experiment, including all samples. Do not generalize a single run to other CPUs, runtimes or hardware. A faster Python candidate is not automatically a real-world mining advantage.


### Recorded run (single host)

| Comparator | Median SHA256d calls/s | Range |
|---|---:|---:|
| generated_winner | 2,172 | 1,649–2,333 |
| generated_baseline | 2,103 | 1,420–2,557 |
| hashlib | 1,754,675 | 889,878–1,770,858 |

Generated winner / generated baseline: **1.033×**. The ranges overlap, so this is inconclusive. Native hashlib remains much faster. Energy was not measured. Eight unit tests passed; see [test log](results/example/tests.txt).

## Docker

```bash
docker build -t satoshilab:0.1.0 .
docker run --rm --network none satoshilab:0.1.0 python -m unittest discover -s tests -v
mkdir -p results/docker-run
docker run --rm --network none -v "$PWD/results/docker-run:/output" satoshilab:0.1.0 python -m satoshilab.evolve --output /output
```

The image runs non-root; ensure the mounted directory is writable by UID 10001 or use a Docker-managed volume. Docker build pulls the public Python image; runtime works offline. Docker was not available in the initial test environment, so the Dockerfile is supplied but the image was not executed there.

## Scientific protocol

- [Research context and primary sources](docs/research.md)
- [Experimental protocol, metrics and limitations](docs/methodology.md)
- [Portuguese project overview](docs/pt-br.md)

## Roadmap (not implemented)

1. Native C/Rust backend, compiler controls and SHA instructions; compare against optimized OpenSSL.
2. Repeat across machines and seeds using paired statistical analysis.
3. Physical power measurement (joules per double hash) and thermal controls.
4. Optional local-model/OpenEvolve adapter with auditable prompts, isolated execution and independently generated tests; do not execute untrusted code directly.
5. Explore FPGA/ASIC designs only under equivalent functionality and energy budgets.

Contributions should include source, tests, raw measurement samples, hardware details, and explicit limitations. Do not submit claims of cryptographic breaks without independent evidence.
