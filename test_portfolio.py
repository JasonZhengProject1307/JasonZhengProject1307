import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.extend(str(ROOT / d) for d in ("safewalk", "kidney-transplant"))
from night import example
from score import is_open, latest_closing_hour, COMPONENT_WEIGHTS
from check_display import compare


class Scores(unittest.TestCase):
    def test_hours(self):
        close = latest_closing_hour("17:00-02:00")
        self.assertEqual(close, 26)
        self.assertTrue(is_open(close, 1))
        self.assertFalse(is_open(close, 2))

    def test_example(self):
        self.assertAlmostEqual(sum(COMPONENT_WEIGHTS.values()), 1)
        scores = example()["safety_by_hour"]
        self.assertEqual(len(scores), 8)
        self.assertTrue(all(0 <= n <= 1 for n in scores))
        self.assertGreater(scores[3], scores[4])


class UI(unittest.TestCase):
    row = dict(sample="example", model="RF", probability=".2134")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            list(compare([self.row], [self.row] * 2))

    def test_missing(self):
        self.assertEqual(list(compare([self.row], []))[0][1], "missing")

    def test_rounding(self):
        self.assertFalse(list(compare([self.row], [dict(self.row, probability=".213")])))
        self.assertTrue(list(compare([self.row], [dict(self.row, probability=".212")])))


class Shell(unittest.TestCase):
    def run_case(self, program, content, valid=True):
        with tempfile.TemporaryDirectory() as folder:
            src, dst = Path(folder, "in"), Path(folder, "out")
            src.write_bytes(content)
            dst.write_bytes(b"old")
            result = subprocess.run(["bash", ROOT / program, src, dst], capture_output=True)
            self.assertEqual(result.returncode == 0, valid, result.stderr)
            return dst.read_bytes()

    def test_crlf_and_final_line(self):
        self.assertEqual(self.run_case("vsc-assembler/encode.sh", b"ADD,2,255\r\nQUIT,0,0"),
                         bytes([14, 255, 32, 0]))

    def test_old_output(self):
        for invalid in (b"PRINT,0,5", b"LOAD,1,256", b"QUIT,0,0\nADD,0,1", b"ADD,0,1"):
            self.assertEqual(self.run_case("vsc-assembler/encode.sh", invalid, False), b"old")

    def test_csv(self):
        sample = (ROOT / "tcp-data-server/example.csv").read_bytes()
        self.assertEqual(self.run_case("tcp-data-server/population.sh", sample),
                         b"2021\t1090\n2023\t1210\n")

    def test_invalid_csv(self):
        self.assertEqual(self.run_case("tcp-data-server/population.sh",
                                       b'key,2001\nERP_P_20,"9', False), b"old")
