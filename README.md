# Project 4 Proof of Work

Benjamin Ishimwe | M17996246 | CS6058

This project uses **Python only** and the built-in `hashlib` module. There are no
pip packages, C files or compilation steps. The package contains no completed
measurements or screenshots. Generate your own results using the steps below.

## 1. Open the project in VS Code

1. Extract the ZIP into a fresh location, such as your Desktop.
2. Open VS Code, choose **File > Open Folder**, and select `pow_m17996246`.
3. Check that `src`, `data`, `build`, and `README.md` appear in the Explorer.
4. Open **Terminal > New Terminal**. All commands below run in this terminal.
5. On macOS, enter `pwd` and `ls`. You should be inside `pow_m17996246` and see `src` and `data`.

## 2. Check Python and select the interpreter

```sh
python3 --version
```

Use Python 3.9 or newer. If Python is missing, install Python 3 from
https://www.python.org/downloads/macos/ and restart VS Code.

In VS Code, open Extensions with **Command+Shift+X** and install **Python** by
Microsoft. Then press **Command+Shift+P**, search **Python: Select Interpreter**,
and choose your installed Python 3 interpreter.

On Windows, use Ctrl instead of Command and replace `python3` with `py -3`.
No virtual environment is required because the program has no external packages.

Use the terminal commands, including their arguments, to run this project.
The editor's Run button alone does not supply a task such as `target` or `solve`.

## 3. Check the input

Open `data/input.txt` and confirm that it contains exactly:

```text
m17996246
```

Save the file. A final newline is allowed. Do not add a label such as `UCID:`.
All remaining files are created when you run the program.

## 4. Record your computer details

```sh
python3 src/pow.py environment
```

Copy the OS and Python version into the environment table in
`report_template.docx`. Take your own screenshot if you want environment evidence.

Suggested screenshot: `data/screenshots/01_environment.png`.

## 5. Task 1 Generate the target at difficulty 20

```sh
python3 src/pow.py target 20
```

The program prints the difficulty, target in hexadecimal, and target in binary.
It creates `data/target.txt`. At difficulty 20, the hexadecimal target has five
leading zeros followed by 59 `f` characters.

**Take screenshot 02** after the command finishes. Include the command and output.
Save it as `data/screenshots/02_target_d20.png` and insert it in the Task 1 space
in your report.

## 6. Task 2 Find a solution

```sh
python3 -u src/pow.py solve
```

The program reads `data/input.txt` and `data/target.txt`, searches for a valid
solution, and creates `data/solution.txt`. It prints your solution, SHA-256 hash,
attempt count and measured search time. Wait until the terminal prompt returns.

**Take screenshot 03** of the command and completed output. Save it as
`data/screenshots/03_solution_d20.png` and insert it in Task 2. Copy your solution,
hash and time into the report fields. Use what your terminal actually shows.

## 7. Task 3 Verify your solution

```sh
python3 src/pow.py verify
```

The output should be `1`. This means your saved solution meets your saved target.
An output of `0` means the solution is invalid. Missing or malformed files produce
an error; run the target and solution commands first.

**Take screenshot 04** showing the command and the result. Save it as
`data/screenshots/04_verification_d20.png` and insert it in Task 3.

## 8. Task 4 Run all 11 CS6058 difficulties

```sh
python3 -u src/pow.py benchmark --course CS6058
```

This runs difficulties **20, 21, 22, ..., 30**, one after another. Keep the computer
awake and leave VS Code and the terminal open. Higher difficulties may take a
long time. While searching, the program prints elapsed seconds and hours about
every 30 seconds. A completed row shows difficulty, solution, attempts, time and
verification result.

The benchmark uses solution strings such as `difficulty:counter`. The entire
string, including the colon, is concatenated with your input. Different prefixes
ensure all 11 solutions are different. These solutions can differ from the
unprefixed solution produced by the earlier `solve` command.

The program creates:

| File | What it contains |
| --- | --- |
| `data/benchmark/results.csv` | Your 11 solutions, timings, attempts, full hashes and targets |
| `data/benchmark/environment.json` | Your OS, Python version and run details |
| `data/benchmark/solution_d20.txt` through `solution_d30.txt` | Your separate solutions |
| `data/benchmark/target_d20.txt` through `target_d30.txt` | Their separate targets |

Each completed CSV row is saved immediately. Do not run a second benchmark in
parallel. Rerunning this command overwrites the same results; copy the folder
first if you want to keep an earlier experiment. Ctrl+C stops the current run.

**Take screenshot 05** showing completed benchmark output. If all lines do not fit,
take additional screenshots while scrolling. Open `results.csv` in VS Code and
copy the values into the 11-row table in your report.

If one difficulty is still searching after **more than six hours**, take a
screenshot showing that difficulty and the program's elapsed-time line. The
assignment permits documenting such an unfinished search. Record it honestly;
do not put an invented solution or time in that row. Save the completed CSV rows
before restarting anything.

## 9. Check all completed results

After all 11 difficulties finish, run:

```sh
python3 src/pow.py check-results
```

The command should confirm that all 11 solutions are distinct and valid. It
recomputes hashes and targets instead of trusting the CSV's validity column.
This checker expects all 11 rows. It will reject an incomplete experiment, so do
not use its output as evidence that a documented six-hour timeout is wrong.

To check one individual result, for example difficulty 30:

```sh
python3 src/pow.py verify --target data/benchmark/target_d30.txt --solution data/benchmark/solution_d30.txt
```

Optional correctness checks:

```sh
python3 -m unittest discover -s src -p test_pow.py -v
```

## 10. Complete your report

1. Open `report_template.docx` in Word. Replace all bracketed fields with your details.
2. Click a screenshot placeholder, remove its text, and use **Insert > Pictures**
   to insert your own screenshot. Resize it to fit the page.
3. Fill in every results-table row using your own `data/benchmark/results.csv`.
4. Complete the comparison using your actual fastest and slowest results. Explain
   that expected work increases with difficulty, while individual times may vary.
5. Remove the template instruction at the beginning and export your finished Word
   report as **report.pdf**, inside `pow_m17996246`. Replace the placeholder PDF.

## 11. Submit

Close any programs writing to the project, then compress the completed
`pow_m17996246` folder. On macOS Finder, right-click the folder and select
**Compress pow_m17996246**. Submit that newly created ZIP to Canvas.

Include your source, input, generated data and completed `report.pdf`.
The download supplied here is a starter package; finish your own run and report
before creating the submission ZIP. Deadline: November 30, 2026, 11:59 p.m.

## Common fixes

| Problem | Fix |
| --- | --- |
| `can't open file ... src/pow.py` | Open the correct project folder and terminal; confirm `src` exists with `ls`. |
| `command not found: python3` | Install Python 3 and restart VS Code. |
| Target or solution file not found | Run `target 20`, then `solve`, then `verify` in order. |
| `hashlib` is reported missing | Do not install a package; select a normal Python 3 interpreter. `hashlib` is built in. |
| Benchmark is still searching | Check the elapsed-time updates, keep the computer awake and let it run. |
| `check-results` reports fewer than 11 rows | The benchmark has not completed all required difficulties. |

## Source files

`src/pow.py` contains the command-line program. `src/test_pow.py` contains optional
correctness checks. `build` is retained to match the recommended project layout;
Python does not need a compiled executable there.
