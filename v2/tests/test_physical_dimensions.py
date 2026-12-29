"""Regression tests for the generator's physical dimension inputs."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V2))

from library.units import DesignSpec, parse_mm


class PhysicalDimensionsTests(unittest.TestCase):
    def test_parse_valid_dimensions(self):
        for value, expected in (("25mm", 25), (" 2.5 MM ", 2.5), ("150", 150)):
            with self.subTest(value=value):
                self.assertEqual(parse_mm(value), expected)

    def test_parse_rejects_nonpositive_or_nonfinite_dimensions(self):
        for value in ("0", "-1mm", "nan", "infmm", "-inf", "invalid"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_mm(value)

    def test_design_spec_rejects_invalid_dimensions(self):
        for index in range(3):
            for invalid in (0, -1, float("nan"), float("inf")):
                dims = [150, 150, 25]
                dims[index] = invalid
                with self.subTest(dims=dims):
                    with self.assertRaises(ValueError):
                        DesignSpec(*dims)

    def test_cli_rejects_invalid_dimensions_before_export(self):
        with tempfile.TemporaryDirectory() as temp:
            for option, value in (("--width", "nan"), ("--height", "-1mm"), ("--side", "0")):
                with self.subTest(option=option, value=value):
                    output = Path(temp) / "design"
                    args = ["--width", "150", "--height", "150", "--side", "25"]
                    index = args.index(option)
                    args[index:index + 2] = [f"{option}={value}"]
                    result = subprocess.run(
                        [sys.executable, str(V2 / "main.py"), *args, "--iterations", "0", "--output", str(output)],
                        capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(option, result.stderr)
                    self.assertIn("positive", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertFalse(output.exists())

    def test_reconstruction_rejects_invalid_side_before_opening_image(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "design"
            result = subprocess.run(
                [sys.executable, str(V2 / "main.py"), "--reconstruct", "missing.png",
                 "--side", "0", "--output", str(output)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("--side", result.stderr)
            self.assertIn("positive", result.stderr)
            self.assertFalse(output.exists())

    def test_cli_valid_dimensions_export_and_reload(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            original = root / "original"
            continued = root / "continued"
            result = subprocess.run(
                [sys.executable, str(V2 / "main.py"), "--width", "150mm",
                 "--height", "100", "--side", "25MM", "--iterations", "10",
                 "--seed", "1", "--output", str(original)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for ext in ("json", "dxf", "svg", "png"):
                self.assertTrue((original / f"design.{ext}").is_file())
            self.assertTrue((original / "design_engrave.dxf").is_file())
            spec = json.loads((original / "design.json").read_text())["spec"]
            self.assertEqual((spec["width_mm"], spec["height_mm"], spec["side_mm"]), (150, 100, 25))
            result = subprocess.run(
                [sys.executable, str(V2 / "main.py"), "--load", str(original),
                 "--width", "175mm", "--continue", "--iterations", "5",
                 "--output", str(continued)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            spec = json.loads((continued / "design.json").read_text())["spec"]
            self.assertEqual((spec["width_mm"], spec["height_mm"], spec["side_mm"]), (175, 100, 25))
            invalid = root / "invalid"
            result = subprocess.run(
                [sys.executable, str(V2 / "main.py"), "--load", str(original),
                 "--width", "0", "--continue", "--output", str(invalid)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("positive", result.stderr)
            self.assertFalse(invalid.exists())


if __name__ == "__main__":
    unittest.main()
