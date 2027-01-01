"""Generate mathematically equivalent SHA-256 Python implementations.

Only trusted, finite templates are executable. No arbitrary LLM code is accepted.
Constants and operations follow FIPS 180-4, sections 4.2.2 and 6.2.
"""
from dataclasses import dataclass, asdict
from itertools import product
import hashlib
import random
import struct

MASK = 0xffffffff
IV = tuple(int(x, 16) for x in """
6a09e667 bb67ae85 3c6ef372 a54ff53a 510e527f 9b05688c 1f83d9ab 5be0cd19
""".split())
K = tuple(int(x, 16) for x in """
428a2f98 71374491 b5c0fbcf e9b5dba5 3956c25b 59f111f1 923f82a4 ab1c5ed5
d807aa98 12835b01 243185be 550c7dc3 72be5d74 80deb1fe 9bdc06a7 c19bf174
e49b69c1 efbe4786 0fc19dc6 240ca1cc 2de92c6f 4a7484aa 5cb0a9dc 76f988da
983e5152 a831c66d b00327c8 bf597fc7 c6e00bf3 d5a79147 06ca6351 14292967
27b70a85 2e1b2138 4d2c6dfc 53380d13 650a7354 766a0abb 81c2c92e 92722c85
a2bfe8a1 a81a664b c24b8b70 c76c51a3 d192e819 d6990624 f40e3585 106aa070
19a4c116 1e376c08 2748774c 34b0bcb5 391c0cb3 4ed8aa4a 5b9cca4f 682e6ff3
748f82ee 78a5636f 84c87814 8cc70208 90befffa a4506ceb bef9a3f7 c67178f2
""".split())

@dataclass(frozen=True, order=True)
class Genome:
    unroll: int = 1
    inline_rotate: bool = False
    algebraic: bool = False
    preallocate: bool = False
    def __post_init__(self):
        if self.unroll not in (1, 2, 4, 8, 16, 64):
            raise ValueError("Unsupported unroll")
        if any(type(x) is not bool for x in (self.inline_rotate, self.algebraic, self.preallocate)):
            raise ValueError("Boolean flags required")

def space():
    return [Genome(*g) for g in product((1,2,4,8,16,64), (False, True), (False, True), (False, True))]

def source(g: Genome) -> str:
    """Produce self-contained source from a whitelisted genome."""
    def rot(x, n):
        return f"(({x} >> {n}) | (({x} << {32-n}) & 0xffffffff))" if g.inline_rotate else f"ror({x}, {n})"
    def sigma(x, ns, shift=None):
        terms = [rot(x,n) for n in ns]
        if shift is not None:
            terms.append(f"({x} >> {shift})")
        return " ^ ".join(terms)
    s = [
        "import struct", f"K = {K!r}", f"IV = {IV!r}",
        "def ror(x, n): return (x >> n) | ((x << (32-n)) & 0xffffffff)",
        "def sha256(data):",
        "    data = bytes(data)", "    bitlen = len(data)*8",
        "    data += b'\\x80' + b'\\x00' * ((55-len(data)) % 64) + struct.pack('>Q', bitlen)",
        "    H = list(IV)", "    for offset in range(0, len(data), 64):",
        "        w = list(struct.unpack_from('>16I', data, offset))",
    ]
    if g.preallocate:
        s.append("        w += [0] * 48")
    s += ["        for j in range(16, 64):", "            x, y = w[j-15], w[j-2]",
          f"            s0 = {sigma('x',(7,18),3)}", f"            s1 = {sigma('y',(17,19),10)}"]
    val = "(w[j-16] + s0 + w[j-7] + s1) & 0xffffffff"
    s.append(f"            w[j] = {val}" if g.preallocate else f"            w.append({val})")
    s += ["        a,b,c,d,e,f,g,h = H", f"        for i in range(0, 64, {g.unroll}):"]
    ch = "(g ^ (e & (f ^ g)))" if g.algebraic else "((e & f) ^ (~e & g))"
    maj = "((a & b) | ((a | b) & c))" if g.algebraic else "((a & b) ^ (a & c) ^ (b & c))"
    for j in range(g.unroll):
        idx = f"i+{j}" if j else "i"
        s += [f"            S1 = {sigma('e',(6,11,25))}",
              f"            t1 = (h + S1 + {ch} + K[{idx}] + w[{idx}]) & 0xffffffff",
              f"            S0 = {sigma('a',(2,13,22))}",
              f"            t2 = (S0 + {maj}) & 0xffffffff",
              "            a,b,c,d,e,f,g,h = (t1+t2)&0xffffffff,a,b,c,(d+t1)&0xffffffff,e,f,g"]
    s += ["        H = [(x+y)&0xffffffff for x,y in zip(H,(a,b,c,d,e,f,g,h))]",
          "    return struct.pack('>8I', *H)", "", "def sha256d(data):", "    return sha256(sha256(data))"]
    return "\n".join(s) + "\n"

def implementation(g: Genome):
    ns = {}
    exec(compile(source(g), "<trusted-sha-template>", "exec"), ns)
    return ns["sha256"], ns["sha256d"]

def reference(data):
    return hashlib.sha256(data).digest()

def reference_double(data):
    return reference(reference(data))

# Public standard known-answer examples; expected answers are hard-coded.
VECTORS = (
    (b"", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    (b"abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"),
    (b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
     "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"),
)
GENESIS = bytes.fromhex("01000000" + "00"*32 +
    "3ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a" +
    "29ab5f49ffff001d1dac2b7c")
GENESIS_DISPLAY = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"

def validate(single, double, seed=123, count=24):
    rng = random.Random(seed)
    for msg, digest in VECTORS:
        if single(msg).hex() != digest:
            raise ValueError("Known-answer mismatch")
    if double(GENESIS)[::-1].hex() != GENESIS_DISPLAY:
        raise ValueError("Historical Bitcoin header mismatch")
    lengths = [0,1,31,32,55,56,63,64,65,79,80,81,119,120,127,128,129,255,1024]
    corpus = [rng.randbytes(n) for n in lengths]
    corpus += [rng.randbytes(rng.randrange(0,513)) for _ in range(count)]
    for msg in corpus:
        if single(msg) != reference(msg) or double(msg) != reference_double(msg):
            raise ValueError("Differential mismatch")
    return len(VECTORS) + 1 + 2*len(corpus)
