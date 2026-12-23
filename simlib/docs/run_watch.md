# Finding wasted time: `run_watch.py`

Every SimLib program watches itself for two kinds of waste, and writes what it finds to one file. It exists because on
2026-12-22 the first power measurement of TST_CMPLX_FLTR5 took 384 s to prepare a table: the program read the file of each
cell again for each of the 62,540 instances. Preparing it now takes about 10 s, and nothing had reported it.

Contents: [See the findings](#1-see-the-findings) · [What is reported](#2-what-is-reported) ·
[What it cannot see](#3-what-it-cannot-see) · [Settings](#4-settings) · [How it works](#5-how-it-works) ·
[The program, function by function](#6-the-program-function-by-function) · [Test](#7-test)

## 1. See the findings

From `/home/martin/IC_Design/Testbenches/NgSpice/SimLib`:

| Command | What it does |
|---|---|
| `vy run_watch.py` | prints every finding so far, from `results/run_watch.log` |
| `vy run_watch.py PROGRAM.py ARGUMENTS` | runs any Python program, also one of another repository, with the watch on |

The main window also prints its findings in the terminal it was started from. The other programs only write them to the
file, because the program that started them may read their output. The file is not in git: each computer has its own.

## 2. What is reported

A **step** is one operation of the main window, as its status line shows it ("Preparing capacitance table…"). In every other
program the whole run is one step.

| Finding | When | Example (TST_CORDIC4, 2026-12-22) |
|---|---|---|
| **REPEATED READS** | a file that did not change was opened for reading more than 20 times in one step | `sta_margin.py` read `DG_AND2_2X1.yml` 781 times: 6,747 unnecessary reads of 31 files |
| **SLOW STEP** | a step took more than 60 s | the functions that used the time, with the seconds of each |

The finding names the functions that read the file, innermost first: `glbls.py:rd_yml < sta_margin.py:_read < ...` means that
`_read` in `sta_margin.py` called `rd_yml` in `glbls.py`.

A simulation in the main window is not reported as slow: its time is the simulator's. For the other programs, the time spent
waiting for a program they started is not counted.

**A finding is a place to look, not a proof of waste.** What to do with one: rule 11 of
`/home/Dropbox/programming/Swift/TwosCmplt/procedures/long_runs.md`.

## 3. What it cannot see

- **Programs that are not in Python** (Swift, Rust, iVerilog, ngspice, xschem).
- **The programs of verilogParse**, unless they are started with `vy run_watch.py PROGRAM.py`.
- **The same work done once in each of many short programs.** Updating the cell models starts three programs per model, and
  until 2026-12-22 two of them read the whole `pinOrder.yml` for every model: half of the time. No program read it often
  enough to be reported; it was found by timing the programs.
- **The same calculation done again and again without reading a file.** It appears only as a slow step, once it takes 60 s.

## 4. Settings

In `run_watch.yaml`: `max_reads` (20), `slow_s` (60 seconds), the operations that are simulations, and the texts. A program
reads it when it starts.

## 5. How it works

- **Repeated reads.** Python can call a function each time a program opens a file (`sys.addaudithook`). The watch counts by
  file name, time of last change and size, so a file that was written again counts as a new file. The count starts at zero at
  each step. In the main window, while no operation runs, it starts again every 10 s, so that a file looked at now and then
  for hours is not reported.
- **Slow steps.** Four times a second, the watch notes which function of ours each thread is working in. If a function is
  seen in half of the looks at a 100 s step, it used about 50 s. This is an estimate: a function that works for less than
  a quarter of a second can be missed.
- **Cost.** Building the table of TST_FILTER_3F with the old program (76,995 reads) took 56.5 s with the reads counted and
  54.8 s without. That is about 3 %, for a program that reads far more than it should.

## 6. The program, function by function

| Function | What it does |
|---|---|
| `install` | starts the watch, once per program; each SimLib program calls it before its other imports |
| `Watch.on_event` | called by Python at each opening of a file; counts it |
| `Watch._callers` | the functions of ours that led to a read |
| `Watch.sample`, `Watch._sampler` | note what each thread is doing, four times a second |
| `Watch.findings` | the findings of the step so far, as text |
| `Watch.finish` | ends a step: writes its findings to the file and starts the next count |
| `step_begin`, `step_end` | called by the main window's status line (`lib/status_line.py`) at the start and end of an operation |
| `main` | the two commands of section 1 |

A new program needs these two lines before its other imports:

```python
import run_watch
run_watch.install()
```

There is no worked example with numbers and no line-by-line part: the program only counts and compares.

## 7. Test

`vy tests/test_run_watch.py` (about 15 s) checks that 20 reads are allowed and 50 are reported, that a file that changes is not
reported, that a slow step names the right function, and that three real programs (`init_static_capacitance.py`,
`sta_margin.py`, `solve_spice_calibration.py`) have no findings on TST_CORDIC4. It fails if a program is not watched, or if a
file is again read once per instance.
