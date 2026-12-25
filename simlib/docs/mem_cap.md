# The memory limit of simulations, and how to waive it

Every simulation started by SimLib, and every program that then handles its results, may use at most **20 GB** of memory
(1 GB = 1024 × 1024 × 1024 bytes). One that needs more is stopped, and a dialog says so. A test bench can be **waived**:
it then has no limit. Designer, 2026-12-22.

Contents: [Waive a test bench](#1-waive-a-test-bench) · [Change the limit](#2-change-the-limit) ·
[Need less memory instead](#3-need-less-memory-instead) · [Why there is a limit](#4-why-there-is-a-limit) ·
[What is limited](#5-what-is-limited) · [How it works](#6-how-it-works) · [Commands, and an example](#7-commands-and-an-example) ·
[The program, function by function](#8-the-program-function-by-function) · [Words used](#9-words-used)

## 1. Waive a test bench

1. Open `/home/martin/IC_Design/Testbenches/NgSpice/SimLib/lib/memory_cap.yaml` in an editor.
2. Under the line `waived:`, add the name of the test bench. The line starts with two spaces:

   ```yaml
   waived:
     - TST_CMPLX_FLTR5
   ```
3. Save the file and run again. The main window need not be restarted: the file is read at every run.

To end the waiver, delete the line. The dialog that appears when the limit is reached gives these same steps, with the
name of the test bench filled in.

**A waived test bench has no limit at all.** If it uses all of the computer's memory (63 GB usable on g22), the
desktop can go down, as it did on g23 on 2026-12-21. Save other work first.

The file is part of the SimLib repository, so a waiver reaches the other machine with `devsync`.

## 2. Change the limit

In the same file, `cap_gb: 20` is the limit for every test bench that is not waived. A mistake in the file (a word where
the number should be, say) never removes the limit: 20 GB applies, nothing is waived, and the terminal shows the mistake.

## 3. Need less memory instead

For iVerilog, the size of the waveform file decides most of it. Before waiving:

- tick *Count Power*: changes are counted during the run, and only the displayed nodes are saved, not the probed instances
  (`docs/Power_Estimation.md` §2.6);
- untick *Save All Nodes*;
- simulate fewer periods (`FinishTime` in the bench's `VerilogSpecs/<bench>.yml`).

Or use Arch Sim + Timing, which calculates power without a waveform file of every node.

## 4. Why there is a limit

On 2026-12-21 at 20:24:49 one `python3` process on g23 reached 50 GB. Linux ran out of memory, stopped that process, and
the desktop session went down with it. The iVerilog run of TST_CMPLX_FLTR5 had already ended at 19:57:42; the process was
one that handled its results. So limiting only the simulators would not have helped: what follows them is limited too.

## 5. What is limited

Each row has a limit of its own; they are not added together.

| Program | At the limit |
|---|---|
| SPICE (ngspice), from the main window or a characterization script (`run_ngspice.run_batch_fifo`) | stopped; dialog, or an error in the terminal for a script |
| iVerilog and Swift simulations | stopped; dialog |
| `tools/iv_run.py` (iVerilog from the command line) | stopped; the explanation is printed |
| Arch Sim and Arch Sim + Timing, with every program they start | stopped; dialog, and the text in the run's window |
| Converting the waveforms for the viewer | stopped; dialog |
| The Waveform Viewer | stopped; dialog |
| GTKWave, and the window's other helpers (netlisting, model building) | they inherit the main window's own limit, each process separately; the program fails with its own message, without the dialog |
| The main window itself, when it loads results (Measure Power, reports, SPICE waveforms) | only the loading step is stopped; dialog; the window stays open |

Not limited: programs started by hand in a terminal (CarrySave `tools/arch_run.py`, `ngspice FILE`). Put
`vy lib/mem_cap.py run BENCH` in front of such a command to limit it (section 7).

## 6. How it works

There are two methods, because stopping the main window would also remove the dialog that explains it.

| | Programs the window starts | The main window itself |
|---|---|---|
| Method | the program runs in a systemd *scope*: a group of processes whose memory the kernel adds up | the kernel refuses to give the process more data memory |
| Set by | `systemd-run --user --scope -p MemoryMax=… -p MemorySwapMax=0 -p OOMPolicy=kill -p KillSignal=SIGKILL` | `resource.setrlimit(RLIMIT_DATA, …)` |
| At the limit | the kernel stops the whole group, and nothing outside it | Python raises `MemoryError` in the step that asked for too much |
| How the window knows | systemd notes `Result=oom-kill` for the scope | `sys.excepthook` receives the `MemoryError` |

**Why the whole group, not each process?** A simulation is several processes: `makeTB.py` starts `vvp`, Arch Sim starts
`tp_run.py`. If only one of them were stopped, the others could continue with a half-finished result.

**Why no swap (`MemorySwapMax=0`)?** With swap, a program at its limit would go on, extremely slowly, using the disk.

**Why `KillSignal=SIGKILL`?** At the limit two programs end the group at the same time: the kernel, with signal 9 ("kill"), and
systemd, which by default sends signal 15 ("please stop"). When systemd was first, a process ended with 15, `tripped` took that for a
run closed by the window, and no dialog appeared: 7 of 300 tries on g23 (2026-12-24). With this setting systemd sends signal 9
too: 0 of 300.

**Why not check the memory once a second and stop the program ourselves?** The window is sometimes busy for seconds, and a
program can take several GB in that time. The kernel checks at every request.

**Without a systemd user session** (some remote or scheduled jobs) the scope cannot be made. Each process is then limited
on its own by `prlimit --data`; it fails with its own memory error, without the dialog. The terminal says so.

**Cost:** about 0.03 s per program started (measured on g22, 2026-12-22).

## 7. Commands, and an example

From `/home/martin/IC_Design/Testbenches/NgSpice/SimLib`:

| Command | Effect |
|---|---|
| `vy lib/mem_cap.py status TST_CMPLX_FLTR5` | the limit, the waived benches, and what applies to this bench |
| `vy lib/mem_cap.py run TST_CMPLX_FLTR5 COMMAND …` | runs any command under that bench's limit |
| `vy lib/mem_cap.py example` | the example below |
| `vy lib/mem_cap.py example --debug` | the same, in Python's debugger |
| `vy tests/test_mem_cap.py` | the test (about 1 s) |

The example is a program that asks for 1 GB in 100 steps, under a limit of 0.3 GB:

1. The limit is 0.3 × 1024³ = 322,122,547 bytes (`limit`).
2. Each step asks for 10,737,418 bytes, 1/100 of 1 GB. So about 322,122,547 / 10,737,418 = 30 steps fit, fewer in practice
   because Python itself needs some memory.
3. At the next step the kernel stops the program. Its exit status is −9 (`r.returncode`): ended by signal 9, "kill".
4. Signal 9 alone does not say why. `c.tripped(-9)` asks systemd, which answers `oom-kill`, so the result is `True` (`hit`).

It prints `limit 322122547 bytes; exit status -9; stopped at the limit: True`.

In the debugger: `n` runs the next line, `s` goes into a function, `p c.cmd` prints the full command, `c` continues, `q` quits.

## 8. The program, function by function

`lib/mem_cap.py`:

| Function | What it does |
|---|---|
| `settings()` | reads `memory_cap.yaml`: the limit in GB and the list of waived benches; 20 GB and no waivers after a mistake |
| `cap_bytes(bench)` | the bench's limit in bytes, or `None` when waived |
| `kernel_cap_ok()` | tries once whether systemd can make a limited scope |
| `wrap(cmd, bench, what)` | the command with its limit, as a `Capped`: `.cmd` is what to start. The process id, output and exit status stay the program's own, so stopping a run works as before |
| `Capped.tripped(returncode)` | after the program ended: was the limit the reason? |
| `limit_self(bench)` | limits the calling process itself; removes the limit when the bench is waived |
| `values(bench, what)`, `message(bench, what)` | the explanation; its text is `memory_cap` in `docs/status_line.yml` |
| `CapExceeded` | the error raised where a function, not the window, ran the program |

In `run_sim_ui.py`, `_install_memory_cap` limits the window and catches its `MemoryError`, and `_memory_cap_dialog` shows the
dialog.

## 9. Words used

| Word | Meaning |
|---|---|
| kernel | the core of Linux, which hands out memory to programs |
| process | one running program |
| scope | systemd's name for a group of processes it did not start itself but keeps count of |
| systemd | the part of Linux that starts and watches programs |
| oom-kill | "out of memory, killed": the reason systemd records when a group was stopped at its limit |
| swap | disk space used as slow extra memory |
| waive | to exempt a test bench from the limit |
