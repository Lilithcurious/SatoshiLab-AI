import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from satoshilab.core import *
from satoshilab.evolve import run, mutate

class TestSHA(unittest.TestCase):
    def test_all_48_genomes(self):
        self.assertEqual(len(space()),48)
        for g in space():
            with self.subTest(genome=g):
                self.assertGreater(validate(*implementation(g),count=3),0)
    def test_large_known_answer(self):
        single,_=implementation(Genome(64,True,True,True))
        self.assertEqual(single(b"a"*1_000_000).hex(),
          "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0")
    def test_bad_implementation_rejected(self):
        with self.assertRaises(ValueError):
            validate(lambda _:b"bad",lambda _:b"bad")
    def test_bad_double_rejected(self):
        with self.assertRaises(ValueError):
            validate(reference,lambda _:b"bad")
    def test_bad_genome(self):
        with self.assertRaises(ValueError):
            Genome(3)
    def test_mutation(self):
        rng=random.Random(9)
        for _ in range(50):
            g=Genome()
            child=mutate(g,rng)
            self.assertEqual(sum(a!=b for a,b in zip(asdict(g).values(),asdict(child).values())),1)
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            r=run(population=2,generations=2,batch=4,repeats=2,output=d)
            p=Path(d)
            self.assertEqual(json.loads((p/"report.json").read_text()),r)
            self.assertEqual(hashlib.sha256((p/"winner.py").read_bytes()).hexdigest(),r["winner_source_sha256"])
            self.assertGreater(r["holdout_validation_checks"],0)
            self.assertIn("hashlib",r["holdout"])
            self.assertGreaterEqual(len(r["holdout"]["hashlib"]["samples_hashes_per_second"]),7)
            self.assertIsNone(r["energy_measurement"])
    def test_bounds(self):
        with self.assertRaises(ValueError):
            run(generations=999)
if __name__=="__main__":
    unittest.main()
