# Research background

Research snapshot: 2027-01-01. This is a targeted review of primary sources, not an exhaustive systematic review.

| Topic | Evidence | Relevance |
|---|---|---|
| SHA-256 | NIST FIPS 180-4 defines padding, 32-bit word schedule, 64 compression rounds and 256-bit digest. | Fixed correctness constraints; implementations must be equivalent. |
| Bitcoin | Bitcoin developer reference describes the consensus-critical 80-byte block header. Proof of work hashes this header twice with SHA-256; the result is interpreted against a target. | Our synthetic 80-byte input matches the byte length, not a live candidate block. |
| AlphaEvolve | Novikov et al. (2025) describe LLM-generated code changes guided by evaluators and evolutionary selection. Reported successes include computing infrastructure and mathematical algorithms. | Inspires proposal, validation, fitness and selection loop; does not establish mining improvements. |
| OpenEvolve | The public repository describes LLM program mutation with MAP-Elites and island populations. | Future integration candidate: replace or complement bounded template proposals in an isolated evaluator. This MVP does not install or invoke OpenEvolve. |
| Industrial mining | Bitmain S21 XP specifications list 270 TH/s, 3645 W and 13.5 J/TH under specified typical conditions (2024 model; not claimed to be best available). | Dedicated hardware is a fundamentally different performance regime. Vendor claims are not measurements made by SatoshiLab. |

## What is established and what is not

- Established: SHA-256 is fully specified and testable; Bitcoin uses SHA256d. More efficient implementations may compute the same digest with less time or energy, without weakening the algorithm.
- Established: AI-guided evolutionary algorithm discovery has been demonstrated in other tasks.
- Hypothesis H1: a bounded code search can produce a Python implementation with higher measured throughput than the default generated implementation on a given computer.
- Hypothesis H2: the approach may eventually identify opportunities in native code or hardware. This is not evaluated here.
- Unsupported: predicting winning nonces better than brute-force search, discovering a full-round SHA-256 vulnerability, outperforming ASICs, or attributing early mining to a specific person or machine. Satoshi's possible PS3 use is motivation only, not evidence of any of these claims.
- No attempt to prove a mathematical speedup, reverse hashes, obtain private keys, or mine Bitcoin is made.

## Primary sources

1. NIST, *Secure Hash Standard (SHS)*, FIPS PUB 180-4 (2015). https://csrc.nist.gov/pubs/fips/180-4/upd1/final
2. NIST, *Cryptographic Algorithm Validation Program: Secure Hashing*. https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/secure-hashing (informal test vectors do not constitute formal certification).
3. Bitcoin Developer Reference, *Block Chain / Block Headers*. https://developer.bitcoin.org/reference/block_chain.html
4. Google DeepMind (2025), *AlphaEvolve: A Gemini-powered coding agent for designing advanced algorithms*. https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/
5. Novikov et al. (2025), *AlphaEvolve: A coding agent for scientific and algorithmic discovery*. https://arxiv.org/abs/2506.13131
6. OpenEvolve project README. https://github.com/algorithmicsuperintelligence/openevolve
7. Bitmain (2024), *S21 XP Specifications*. https://support.bitmain.com/hc/en-us/articles/35383015643673-S21-XP-Specifications
