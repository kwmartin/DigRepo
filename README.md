# DigRepo

<!-- about:begin -->

## What DigRepo is for

DigRepo is a set of tools, libraries and examples for designing digital circuits that are to be built as integrated circuits (ICs). Much of it is also useful for analog IC design. It has two main goals:

1. to be a useful teaching tool for digital IC design at a low level (transistors, cells and gates), using modern technologies;
2. to be a useful tool for estimating and minimizing the power dissipated by digital circuits.

It has many secondary goals as well; they are described in the sections below.

## Before you start

DigRepo needs three open-source tools: **Xschem** (the schematic editor), **NgSpice** (the transistor-level circuit simulator) and **Icarus Verilog** (`iverilog`, the digital, Verilog-level simulator). The versions in Ubuntu 24.04 are older than the ones we use, and Xschem needs a few small corrections that come with DigRepo. How to install them: [Xschem, NgSpice and Icarus Verilog](docs/Test_DigRepo.md#22-xschem-ngspice-and-icarus-verilog). We assume that you already know how to use them.

DigRepo also needs these Ubuntu packages: `sudo apt install python3-venv libverilog-perl libxcb-cursor0 xvfb gtkwave`. **libverilog-perl** has `vppreproc`, which prepares the Verilog for every simulation; **libxcb-cursor0** is needed to open the simulation window; **xvfb** gives Xschem a virtual screen, for the tests and for drawing schematics without a window; **gtkwave** has `vcd2fst`, which makes waveform files smaller. `setup.sh` checks that they are installed, and prints the command to type if one is missing. All programs that must be installed first: [Cloning and setting up](docs/Test_DigRepo.md#2-cloning-and-setting-up).

The project is developed and run on Ubuntu 24.04, and uses Python 3.12 extensively.

To simulate with Arch Sim (our faster simulator, which calculates every bus once per clock period) in **Swift**, **Julia** or **Rust**, that language must be installed; Arch Sim also runs in Python. How to install them: [Swift, Julia and Rust](docs/Test_DigRepo.md#21-swift-julia-and-rust).

## Simulation and test benches made easier

A major secondary goal is to hide much of the difficulty of simulating circuits with NgSpice. Much of the work of making test benches, at both the SPICE (transistor) level and the Verilog (digital) level, is done for you.

## One waveform viewer for analog and digital signals

We never managed to use NgSpice's own plotting properly, so we replaced it. We also replaced the graphing of GTKWave (a digital waveform viewer, which we do like), so that a single interface shows both SPICE and digital signals.

We think our Waveform Viewer is good. To a large degree it is based on copying the viewer of Dolphin's SMASH simulator, an excellent alternative that we highly praise. Ours has since drifted away from SMASH's viewer, so consider it an alternative rather than a copy.

To use the viewer well you need to memorize its keyboard shortcuts; pressing **F2** displays them.

## The waveform viewer on its own

The Waveform Viewer can also be downloaded by itself, to look at the results of earlier simulations without installing DigRepo. It opens two kinds of file: `.vcd` (digital signals, from Icarus Verilog and other Verilog simulators) and `.raw` (voltages and currents, from a transient analysis in NgSpice). Python and everything else it needs are in the package.

It runs on 64-bit Intel or AMD Linux with a desktop and glibc (the system's C library) 2.34 or newer, such as Ubuntu 22.04 or later; `ldd --version` shows your version. So far it has been tested on Ubuntu 24.04 only. The download is 112 MB, and 326 MB when uncompressed.

**Download and uncompress it**, in any folder:

```sh
wget https://github.com/kwmartin/DigRepo/releases/download/wv/wv.tar.gz
tar xzf wv.tar.gz
cd wv
```

**Run it with the two sample files** that come with it. Close the first window to get the terminal back:

```sh
./wv samples/counter.vcd
./wv samples/inverter.raw
```

- `counter.vcd` is a 4-bit counter and a sine generator: a window opens with the signals `CLK`, `CNT`, `INIT` and `SINE`.
- `inverter.raw` is a CMOS inverter driving a capacitor: a window opens with two graphs, one of voltages and one of currents.

For your own files, type `./wv FILE`. In the window, **F1** opens the guide, **F2** shows or hides the keyboard shortcuts, and **Ctrl+S** saves the waveforms as PDF, PNG or JPG. The guide is also the file `README.md` in the `wv` folder; it has a short tutorial on each sample. To remove the viewer, delete that folder.

## Struct: fast, bit-accurate simulation

We have also developed a higher-level simulation method, called **Struct**. It is bit-accurate (every bit of every signal is the same as in the gate-level circuit), can optionally estimate power and timing, and runs much faster than Icarus Verilog. Struct simulations can run in Python, Swift, Julia or Rust. We estimate the simulation speed of Struct to be similar to that of Verilator; but, Struct can also estimate power and timing which Verilator can not; and Struct simulations verify the correctness of your schematics which Verilator does not.

Struct reads its netlists (the lists of cells and their connections) in a YAML netlist format. How to write one, with an example and the exact definition: [The Struct netlist format](carrysave/docs/Struct.md). The YAML netlists are generated automatically by parsing Verilog. The Verilog is produced by netlisting your Xschem schematics. The format is intended as a starting point for a general standard for architectural netlists. The flow from Xschem schematics to YAML Struct netlists is automated; the simulations reflect the correctness of the actual schematics not just code as is the case for Verilator.

The round trip from Xschem to Verilog to Struct YAML and back to automatically generating Xschem schematics and symbols is complete; see Xschem below.

## Two's complement libraries

To support high-level modelling of digital circuits, the project includes "Two's Complement" libraries for Python, Swift, Julia and Rust. They come with unit tests that check both that each library works and that the libraries agree with each other. A secondary goal is to propose a standard for two's-complement functions and libraries. These libraries are intended to make high-level bit accurate simulations easier to generate; we have a number of examples in [Swift Examples](twoscmplt_swift/Examples)

## A standard digital library

DigRepo includes a standard digital cell library, which many of the examples use. It is similar to many other digital libraries that are available and is not meant to be special, but it is reasonable, well exercised, and moderately complete. It also contains flip-flops optimized for significant power reductions, which we believe is new.

It should be possible to replace this library with another available library; doing so is outside the scope of the project.

## Timing and power models, calibrated automatically

For power estimation and simulation, we have automated the calibration of our standard digital library to timing and power models in Icarus Verilog, in Swift, and in our high-level Struct modelling. We think it would be straightforward to port this calibration to other digital libraries; unfortunately, we do not expect to have the resources to do so in the near future.

## Transistor models

Our NgSpice simulations use "fictitious" models, compiled with OpenVAF (a Verilog-A compiler) into BSIM-IMG models (BSIM-IMG is a standard model for multi-gate transistors). They are somewhat similar to generic models for a 20 nm process, but their parameters are at best guesses: they should not be considered accurate. They have been chosen to give what is hoped to be representative delays for inverters and small logic gates. They have been included to illustrate using our standard digital library, calibrating it for use with iVerilog, and using it in the examples.

For accurate predictions, they need to be replaced by alternatives compiled by OpenVAF. With alternative models being used, then power and delay should approximately scale similar to how the delay and power of the inverters scale.

## Examples

The project comes with many examples. We are working towards more complex signal-processing examples; there are many carry/save and generate/propogate adders, a number of fixed-coefficient multipliers;
  there is a third-order complex band-pass filter with finite zeros, and a couple of complex resonators (that is oscillators having accurate sinusoidal outputs that are 90&deg; out of phase). One example is a fifth-order complex band-pass filter that is equivalent complexity to a 10'th order real filter; predicting the speed and power of such a filter using NgSpice is not possible. There are two examples for adaptive tracking filters; one is for tracking a single real sinusoid; a second example can track and isolate two independent sinusoids using a *resonator-in-a-loop* architecture. These two examples were primarily designed by AI including the schematics and testbenches.

Our best example to date is a 24-bit, complex-output Direct Digital Frequency Synthesizer (DDFS: a circuit that generates the sine and cosine of a programmable frequency from an accumulator). In a 20 nm technology we think it:

- clocks at better than 2 GS/s (gigasamples per second);
- dissipates a little more than 25 mW;
- has only a six period latency;
- needs 5000 gates from our digital library;
- has a spurious-free dynamic range of 139 dBc (the largest unwanted tone is 139 dB below the wanted one, "dBc" meaning decibels relative to the carrier), and an average noise density of −217 dBc/Hz with a 1 GHz clock.

The dynamic range prediction is accurate, the speed and delay are guesses. These DDFSs are small enough, in power and in area, for a large number of them to be used in a single IC. DDFSs are critical in applications such as digital communications, phased-array receivers and range finding. We are working on some phased-array examples for the future; we hope our Struct simulator is fast enough to simulate these applications with bit level accuracy.

The test bench of this DDFS is `TST_CORDIC4`. `TST_QD_DDFS24` is an earlier version, based on a ROM (a table of stored values); it is deprecated, so please use `TST_CORDIC4` instead.

## Support, and working with Claude

Support for this project is currently minimal, especially since we want to keep moving it forward, and we expect that users will have difficulties. However, we have gone out of our way to include extensive Markdown (`*.md`) files in the `docs` folders of the sub-repositories (for example `carrysave/docs` and `simlib/docs`). When you have trouble, point Claude (Anthropic's AI assistant) at these files, and Claude should solve the problem.

We believe that today one cannot do circuit design without using Claude continuously: times have changed! Indeed, we find that our Struct approach with YAML netlists is very amenable to working with AI, for debugging and even for having the AI suggest improvements. We highly recommend this as an area of research for students, and we think this project would be a good starting point.

## Xschem schematic capture

In support of using AI for digital circuit design, we have developed tools that go from Xschem schematics to Struct netlists and **round-trip** back to schematics with identical netlists (both spice and verilog). We have also developed a number of **operations** that allow for generating, moving, and transforming Xschem schematic components. Adding these tools to the automatic test-bench generation and timing and power simulation gives a complete suite for using AI to generate digital circuits.

The author feels that an IC design is captured primarily by its schematics, and has found Xschem to be the only open-source schematic capture program that competes with, and even surpasses, the commercially available alternatives. In addition, Xschem stores symbols and schematics in well-documented ASCII files, which makes it very amenable to being used with AI agents, unlike the commercially available alternatives.

Xschem's home page: [xschem.sourceforge.io](https://xschem.sourceforge.io/stefan/index.html).

## Suggestions

Please consider making suggestions for improvements.

We have only recently gone live and would like to hear from you: a) if something does not work, with a couple of pointers to why, or b) if it worked, but could be better. Write to martin@granitesemi.com.

<!-- about:end -->

The description above is generated: edit `docs/about.yaml`, then run
`.venv/bin/python tools/readme_about.py` (explained in `docs/readme_about.md`).

Licences: `LICENSE`, `REUSE.toml` and `LICENSES/`; the credits page `licenses/THIRD_PARTY.md` is generated from the
register `licenses/requirements.yaml` by `tools/third_party.py` (explained in `docs/third_party.md`).

## This repository

A single downloadable repository that gathers the IC-design flow: the xschem cell libraries,
the Verilog parser / testbench flow, and the Python analysis and characterization code. It is a
**mirror** — every folder is copied one-way from the source repositories by `sync/sync.py`,
guided by the manifest in `sync/manifest.yaml`. Development stays in the sources; DigRepo only
receives copies, and each sync commit names the source-repo commits it came from.

## What is here

| folder | copied from | what it is |
|---|---|---|
| `std28_lib/` | std28_lib (xschem submodule) | the xschem schematic/symbol cell libraries + `TECH_DIG.inc` |
| `simlib/` | SimLib | simulation / characterization code |
| `verilogparse/` | verilogParse | the Verilog parser and testbench-generation flow, with `ply/` and `pyverilog/` inside it — diverged upstream copies we maintain |
| `carrysave/` | CarrySave | carry-save multiplier models and cost evaluation |
| `sync/` | DigRepo | the manifest and the sync script that produce the copies |
| `tests/` | DigRepo | this repo's own unit tests |

`paths.yaml` + `digpaths.py` name the locations; `work/` (git-ignored) holds staging and
simulation output.

## Install

```sh
sh setup.sh
```

creates `.venv/`, installs the pinned `requirements.txt`, writes `xschem/xschemrc` from
`xschem/xschemrc.tmpl`, and installs the commit hook. In each new terminal, type this in DigRepo's top folder:

```sh
. .venv/bin/activate
```

Many documents in the copied folders give commands that start with `vy`, for example `vy tools/analyze.py cmplx_fltr5`. `vy` is the
project's Python: after the line above it is `.venv/bin/python`, in every folder. Some of these documents also name the designer's own
folders; in DigRepo they are `carrysave/`, `simlib/`, `verilogparse/` and `std28_lib/`.

## Keeping it in sync

Do **not** edit the copied folders by hand — a commit-msg hook refuses hand commits that touch
them. Fix the problem in the source repository, then re-run `sync/sync.py`; the manifest
(`sync/manifest.yaml`) is the only list of what is copied.

std28_lib follows marks set in a window, which `sync/sync.py` opens when it is started without arguments
(how to use it: `docs/Help.md`, also in the window's Help menu; how it works: `docs/deps_ui.md`). They are kept in `sync/updates.yml`: a test bench marked Include is updated together with everything it uses, a
branch marked Exclude is removed, and all other files of the copy are left as they are.
`sync/selection.lock.yaml` (generated) records the cells included and the source commits.

- **Publish today's work:** `vy tools/publish.py`, on g22 or g23 (`docs/publish.md`): copies every source and puts the result on GitHub.
  The tests run at night (`docs/nightly.md`).
- **Add a testbench:** mark it Include in the window, look at Dry-run, press Update. The window lists every
  file first and asks; then it copies, tests and commits, for std28_lib only.
- **Sync all sources:** `sync/sync.py --dry-run`; cells DigRepo does not have yet are listed and held, and
  `sync/sync.py --accept-new` publishes them.
- **Take a folder out of the std28_lib copy** without marking it: `sync/sync.py --sources FILE --move-aside std28_lib km_lib`.
- **Add an exception** (a file or folder outside these rules):
  `sync/sync.py --sources FILE --add-extra std28_lib km_lib/sym/X.sym --note "why"`; remove one
  with `--remove-extra`. The list is `sync/extras.yaml`, which can also be edited by hand.
- **Is a sync needed?** `sync/sync.py --sources FILE --check`: exit 0 = up to date, 1 = needed.

How to clone DigRepo and test the clone: `docs/Test_DigRepo.md` (`tools/test_clone.py` runs every test).

How `sync/sync.py` works, with a worked example and every line explained: `docs/sync.md`
(`sync/sync.py --example --debug` steps through the example).

## Licence

Apache-2.0, except `std28_lib/` (LPPL-1.3c, modified files must be renamed) and third-party files: see `LICENSE`,
`REUSE.toml` and `licenses/THIRD_PARTY.md`.

## Status

We have just gone public (December 2026). The project is still being developed, so expect rough edges and frequent updates.
If something does not work, or could be better, please tell us: see [Suggestions](#suggestions).
