# Experimental protocol

## Research question

Does evolutionary selection improve a portable Python SHA256d implementation relative to a fixed, independently validated template baseline, on the particular host?

## Correctness gate

Each generated candidate must pass three hard-coded SHA-256 known-answer examples (empty input, abc, multi-block padding boundary example), a historical Bitcoin genesis header digest (display byte order reversed), and deterministic differential testing against hashlib for both single and double hashes. Tests cover padding edges 55/56, 63/64, 119/120 bytes, 80-byte headers and longer arbitrary inputs. The unit suite also validates one million 'a' bytes, all 48 genomes, mutation and invalid input, and an end-to-end run. The winning candidate is revalidated on a separate seed with more random inputs.

Testing is finite, not formal proof of equivalence or CAVP certification. The trusted generator uses a closed genome schema, not externally supplied source. Python exec is used solely for internal template code; it is not a sandbox for adversarial programs.

## Search and measurement

1. Draw initial population using seeded pseudorandomness; include fixed baseline.
2. Generate source from each genome; validate before timing.
3. Warm up and record repeated single-thread wall-clock batches using perf_counter_ns.
4. Score using median complete SHA256d calls/second on identical training inputs.
5. Retain highest-scoring candidates, mutate one field, and use random unexplored genomes when needed. Reuse cached scores for elite selection.
6. Select best scored genome, then test on independently seeded random 80-byte data, four times training batch size.
7. Benchmark winner, baseline and standard hashlib SHA256d using randomized interleaved order over at least seven rounds. Save each rate, medians, extrema and ratios.
8. Save generated source and SHA-256 file fingerprint. No live network requests, mining template, nonce search, pool shares or targets.

The reported speedup is median winner throughput divided by median comparator throughput, not a paired confidence interval. A result close to 1 with overlapping ranges is inconclusive. Even a larger difference requires replicated primary experiments across runs and machines. Search may overfit timing noise, which is why holdout measurement is reported separately. Seeded input generation is reproducible in the recorded Python environment; observed selection and timings are not deterministic.

## Interpretation and limitations

- H1 is exploratory; performance is sensitive to CPU frequency, scheduler, VM contention, thermal state, runtime and compiler. Run at idle with fixed CPU affinity/frequency where appropriate and report hardware. CPU model may be unavailable through platform.processor on containers.
- The candidate uses pure Python while hashlib usually delegates to optimized native code. Report both to avoid an unfair baseline claim.
- Energy is not measured: report field is null; wall-clock speed is not a reliable proxy for joules.
- Synthetic inputs have no live target or proof-of-work constraints. The measurement is throughput of complete double-hash calls, not network hashrate or profitability.
- The MVP does not call LLMs, AlphaEvolve or OpenEvolve. It implements a deterministic-template genetic search with adaptive fitness, the offline simplest form of the proposed approach.
- The source is dependency-free but not formally verified or suitable as production cryptography. Prefer audited libraries in production.
- Future work: pre-registered comparison over multiple seeds, paired analysis of per-round rates, confidence intervals, native and hardware backends, and energy instrumentation.

## Reproduce

Run from repository root using Python 3.11+. Use the exact settings in the included report and a fresh output directory. The standard-library tests run without network. Run separately on multiple seeds with the same computer and fixed batch size; retain all reports, including negative findings.
