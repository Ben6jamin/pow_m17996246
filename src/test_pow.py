"""Checks for target boundaries, generic input, tampering."""
import tempfile
import unittest
from pathlib import Path

from pow import (digest_hex, make_target, read_target, read_text,
                 search, verify, write_text)


class ProofOfWorkTests(unittest.TestCase):
    def test_target_bit_pattern(self):
        for difficulty in (0, 1, 19, 20, 21, 30, 255, 256):
            self.assertEqual(f"{make_target(difficulty):0256b}",
                             "0" * difficulty + "1" * (256 - difficulty))

    def test_invalid_difficulty(self):
        for difficulty in (-1, 257):
            with self.assertRaises(ValueError):
                make_target(difficulty)

    def test_inclusive_comparison(self):
        value = int(digest_hex("message", "nonce"), 16)
        self.assertTrue(verify("message", "nonce", value))
        self.assertFalse(verify("message", "nonce", value - 1))

    def test_python_search_and_changed_message(self):
        target = make_target(12)
        solution, attempts, seconds = search("privacy-study", target)
        self.assertTrue(verify("privacy-study", solution, target))
        self.assertEqual(attempts, int(solution) + 1)
        self.assertGreater(seconds, 0)
        self.assertFalse(verify("changed-input", solution, target))

    def test_different_prefixes(self):
        solutions = [search("other-student", make_target(d), f"{d}:")[0]
                     for d in range(5, 16)]
        self.assertEqual(len(set(solutions)), 11)

    def test_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "value.txt"
            write_text(path, f"{make_target(20):064x}")
            self.assertEqual(read_target(path), make_target(20))
            path.write_bytes(b"message with spaces \r\n")
            self.assertEqual(read_text(path), "message with spaces ")
            path.write_text("xyz", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_target(path)

    def test_standard_sha256_vector(self):
        self.assertEqual(digest_hex("a", "bc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")



if __name__ == "__main__":
    unittest.main()
