#!/usr/bin/env python3
"""Project 4: SHA-256 proof of work. Python 3.9+, standard library only.

All operations use Python and its built-in hashlib module.
Run with --help for the command interface.
"""
import argparse
import csv
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MAX_HASH = (1 << 256) - 1
FIELDS = ["difficulty", "solution", "hash", "target", "attempts",
          "seconds", "valid", "engine"]


def make_target(difficulty):
    """Exactly d leading zero bits, then 256-d one bits."""
    if not 0 <= difficulty <= 256:
        raise ValueError("difficulty must be between 0 and 256")
    return (1 << (256 - difficulty)) - 1


def read_text(path):
    # Text files contain one value. Remove only terminal CR/LF, not spaces.
    return Path(path).read_text(encoding="utf-8").rstrip("\r\n")


def write_text(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(str(value) + "\n", encoding="utf-8")


def read_target(path):
    text = read_text(path)
    if len(text) != 64 or any(c not in "0123456789abcdefABCDEF" for c in text):
        raise ValueError("target must contain exactly 64 hexadecimal characters")
    return int(text, 16)


def digest_hex(message, solution):
    return hashlib.sha256((message + solution).encode("utf-8")).hexdigest()


def verify(message, solution, target):
    return int(digest_hex(message, solution), 16) <= target


def search(message, target, prefix="", progress=False):
    """Try prefix+0, prefix+1, ... until SHA256(message||solution) <= target."""
    if not 0 <= target <= MAX_HASH:
        raise ValueError("target is outside the SHA-256 range")
    started = time.perf_counter()
    next_update = 30.0
    base = hashlib.sha256((message + prefix).encode("utf-8"))
    counter = 0
    while True:
        candidate = base.copy()
        candidate.update(str(counter).encode("ascii"))
        if int.from_bytes(candidate.digest(), "big") <= target:
            solution = prefix + str(counter)
            break
        counter += 1
        # Check the clock occasionally, not on every SHA-256 computation.
        if progress and counter & 65535 == 0:
            elapsed = time.perf_counter() - started
            if elapsed >= next_update:
                print(f"Still searching: {counter:,} attempts, "
                      f"{elapsed:.1f} seconds ({elapsed / 3600:.3f} hours)", flush=True)
                next_update = elapsed + 30.0
    elapsed = time.perf_counter() - started
    if not verify(message, solution, target):
        raise ValueError("search returned an invalid solution")
    return solution, counter + 1, elapsed


def benchmark(args):
    low, high = (20, 30) if args.course == "CS6058" else (16, 26)
    message = read_text(args.input)
    folder = Path(args.output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    metadata = {
        "message": message, "course": args.course, "engine": "python",
        "os": platform.platform(), "python": sys.version,
        "crypto": "Python standard library hashlib.sha256",
        "clock": "time.perf_counter; search wall seconds",
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "solution_format": "difficulty:counter; counter starts at 0 for each row",
        "execution": "sequential; one search at a time"
    }
    write_text(folder / "environment.json", json.dumps(metadata, indent=2))
    # Each difficulty has its own prefix, so all 11 solution strings differ.
    # Flush each row so completed results survive an interruption.
    with (folder / "results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        stream.flush()
        for difficulty in range(low, high + 1):
            print(f"Searching difficulty {difficulty} ...", flush=True)
            target = make_target(difficulty)
            solution, attempts, elapsed = search(message, target, f"{difficulty}:", progress=True)
            row = dict(difficulty=difficulty, solution=solution,
                       hash=digest_hex(message, solution), target=f"{target:064x}",
                       attempts=attempts, seconds=f"{elapsed:.6f}", valid=1,
                       engine="python")
            writer.writerow(row)
            stream.flush()
            write_text(folder / f"solution_d{difficulty}.txt", solution)
            write_text(folder / f"target_d{difficulty}.txt", f"{target:064x}")
            print(f"d={difficulty} solution={solution} attempts={attempts} "
                  f"seconds={elapsed:.6f} valid=1", flush=True)
    print("Saved:", folder / "results.csv")


def check_results(args):
    message = read_text(args.input)
    with Path(args.results).open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    low, high = (20, 30) if args.course == "CS6058" else (16, 26)
    if [int(row["difficulty"]) for row in rows] != list(range(low, high + 1)):
        raise ValueError("results must contain the 11 required difficulties in order")
    if len({row["solution"] for row in rows}) != 11:
        raise ValueError("the 11 solutions must be different")
    for row in rows:
        target = make_target(int(row["difficulty"]))
        actual = digest_hex(message, row["solution"])
        if row["target"] != f"{target:064x}" or row["hash"] != actual:
            raise ValueError("stored target or hash does not match recomputation")
        if not verify(message, row["solution"], target) or row["valid"] != "1":
            raise ValueError("invalid proof of work in results")
        counter = int(row["solution"].split(":")[1])
        if int(row["attempts"]) != counter + 1 or float(row["seconds"]) <= 0:
            raise ValueError("invalid attempt count or elapsed time")
    print("PASS: all 11 solutions are distinct and independently verified.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    target_cmd = commands.add_parser("target", help="generate and save a 256-bit target")
    target_cmd.add_argument("difficulty", type=int)
    target_cmd.add_argument("--output", type=Path, default=DATA / "target.txt")
    solve_cmd = commands.add_parser("solve", help="find and save a proof of work")
    verify_cmd = commands.add_parser("verify", help="print only 1 (valid) or 0 (invalid)")
    for cmd in (solve_cmd, verify_cmd):
        cmd.add_argument("--input", type=Path, default=DATA / "input.txt")
        cmd.add_argument("--target", type=Path, default=DATA / "target.txt")
        cmd.add_argument("--solution", type=Path, default=DATA / "solution.txt")
    commands.add_parser("environment", help="print OS and Python version")
    bench = commands.add_parser("benchmark", help="record all 11 required difficulties")
    bench.add_argument("--input", type=Path, default=DATA / "input.txt")
    bench.add_argument("--course", choices=["CS6058", "CS5158"], default="CS6058")
    bench.add_argument("--output-dir", type=Path, default=DATA / "benchmark")
    check = commands.add_parser("check-results", help="independently validate benchmark CSV")
    check.add_argument("--input", type=Path, default=DATA / "input.txt")
    check.add_argument("--course", choices=["CS6058", "CS5158"], default="CS6058")
    check.add_argument("--results", type=Path, default=DATA / "benchmark" / "results.csv")
    args = parser.parse_args()
    try:
        if args.command == "target":
            target = make_target(args.difficulty)
            write_text(args.output, f"{target:064x}")
            print(f"Difficulty: {args.difficulty} bits")
            print(f"Target (hex): {target:064x}")
            print(f"Target (binary): {target:0256b}")
            print("Saved:", args.output)
        elif args.command == "solve":
            message, target = read_text(args.input), read_target(args.target)
            solution, attempts, elapsed = search(message, target, progress=True)
            write_text(args.solution, solution)
            print("Input:", message)
            print("Solution:", solution)
            print("SHA256(m||s):", digest_hex(message, solution))
            print("Target (hex):", f"{target:064x}")
            print("Attempts:", attempts)
            print(f"Seconds: {elapsed:.6f}")
            print("Saved:", args.solution)
        elif args.command == "verify":
            print(int(verify(read_text(args.input), read_text(args.solution), read_target(args.target))))
        elif args.command == "environment":
            print("Operating system:", platform.platform())
            print("Python:", platform.python_version())
            print("SHA-256 library: Python hashlib")
        elif args.command == "benchmark":
            benchmark(args)
        elif args.command == "check-results":
            check_results(args)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
