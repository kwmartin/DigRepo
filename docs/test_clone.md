# test_clone.py: run every test of a clone

`tools/test_clone.py` runs all tests of a DigRepo clone, compares simulated circuits with their expected values, and says what passed.
The words clone, test bench, recorder and expected values are explained in `docs/Test_DigRepo.md`.

Contents: [How to run it](#how-to-run-it) · [1. What it does, in short](#1-what-it-does-in-short) · [2. How a result is judged](#2-how-a-result-is-judged) ·
[3. Settings](#3-settings) · [4. What every subroutine does](#4-what-every-subroutine-does) · [5. Checks of the program itself](#5-checks-of-the-program-itself)

## How to run it

From the clone's top folder, after `sh setup.sh`:

| Command | What it does |
|---|---|
| `.venv/bin/python tools/test_clone.py` | everything |
| `.venv/bin/python tools/test_clone.py --quick` | the program tests and one test bench, about 40 s |
| `.venv/bin/python tools/test_clone.py CORDIC REGS18` | only the tests with one of these words in their name |
| `.venv/bin/python tools/test_clone.py --list` | prints the names and runs nothing |

It needs no screen, and prints one line for each test when that test has ended:

```
pass     0.2 s  std28_lib/integrity
...   simulating TST_KM_COEFF_GEN6
pass    30.8 s  TST_KM_COEFF_GEN6: 17085 of 17085 recorded values right
```

`pass`, `FAIL` or `skip` comes first, then the time, the name and the details. The last line counts them. The exit status is 1 if a test
failed, else 0, so that another program can use the result. Everything a test printed is in `work/tests/<date and time>/<test>.log`.

Do not start it twice at the same time in one clone, or while a simulation runs there: they would write the same files. To test
faster, use several clones and give each a part of the names.

## 1. What it does, in short

| Step | What happens |
|---|---|
| 1. Find the tests | every file `tests/test_*.py` of simlib, verilogparse and sync; the checks listed under `programs`; every bench with a schematic and expected values; the benches of `run_only` |
| 2. Choose | by the names and `--quick`; a test that needs a bench simulated first is skipped when that bench is neither chosen nor simulated earlier |
| 3. Run the program tests | up to 6 at a time. verilogparse's run one after another, because some of them write the same file |
| 4. Simulate the benches | one after another, because they share the files in `work/simulations`. Each is run by `simlib/tools/iv_run.py`, which does the same as Run Simulation in the window. Cell models are built when they are missing |
| 5. Compare | the recorder files with the expected values (section 2) |
| 6. Run the tests that needed a bench | `test_run_watch` (after `TST_CORDIC4`) and `test_step_fingerprints` (after `TST_CNTR8D`) |

## 2. How a result is judged

A **program test** passes if it ends with exit status 0 within 200 s. If it prints a line that starts with `SKIPPED`, the line is shown.

A **test bench** passes if all of these are true:

1. `iv_run.py` ends without an error, within 1,800 s.
2. The simulator's list of input files, `work/simulations/in_files`, names no file or folder outside the clone. This finds a program that still
   uses the designer's folders.
3. Every recorder file was written by this run, not by an earlier one.
4. Every expected value is found in its line. Capitals and leading zeros do not matter: `00000A` equals `a`. An unknown value (`x`) is wrong.

If a value is wrong, the first one is shown: the file, the line (counted from 0), what is there and what was expected.

A bench of `run_only` has no expected values. It passes on 1 and 2 alone, which says that it runs, **not that its results are right**.

## 3. Settings

`tools/test_clone.yaml` holds only what cannot be found from the files:

| Entry | Meaning |
|---|---|
| `test_files` | the folders with test files, and whether they may run together |
| `programs` | other checks: name, folder, arguments for Python |
| `run_only` | benches without expected values that are simulated all the same |
| `quick` | the benches of `--quick` |
| `needs` | a test, and the bench that must be simulated before it |
| `skip` | a test that is not run, with the reason, which is shown |
| `limits_s`, `at_once` | the longest times in seconds; how many program tests run together |
| `texts` | the printed texts |

## 4. What every subroutine does

| Subroutine | What it does |
|---|---|
| `program_tests` | makes the list of program tests: name, folder, arguments, and whether it may run with others |
| `expected_file` | the path of a bench's `.expected.yml` |
| `bench_tests` | the benches that have both a schematic and expected values, and those of `run_only` |
| `environment` | the settings for the started programs: the clone's `work` folder, no screen, and a name for the commits that the sync tests make in temporary repositories |
| `run` | runs Python with some arguments, writes its output to a file, and stops it after the time limit |
| `same` | compares two hexadecimal words |
| `recorders` | reads the two forms of an expected-values file: `lines` with `words` (a cell), and `recorders` (a whole bench) |
| `compare` | compares the recorder files with the expected values and finds the first wrong one |
| `files_outside` | the files outside the clone that the simulator was given |
| `test_bench` | simulates one bench and judges it (section 2) |
| `test_program` | runs one program test and judges it |
| `Report`, with `__init__`, `line` and `do` | runs a test, prints its line and counts the results. A test that cannot be run at all counts as failed |
| `choose` | decides from the command line what is run and what is skipped |
| `main` | does steps 1 to 6 |

## 5. Checks of the program itself

`tests/test_test_clone.py` gives the comparison right, wrong, missing, too short and old recorder files, and checks that only the right
ones pass. No simulation is needed.

There is no line-by-line part: this program only starts other programs and compares words, and `tools/test_clone.yaml` and section 4 explain
the rest.
