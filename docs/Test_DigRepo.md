# Testing DigRepo from GitHub

How DigRepo gets to GitHub, how to clone it, how to test the clone, what has been tested so far, and how to test more. State: 2026-12-24.

**In short:** clone, set up, and run all tests:

```sh
git clone https://github.com/kwmartin/DigRepo.git ~/DigRepo_test
cd ~/DigRepo_test
sh setup.sh
.venv/bin/python tools/test_clone.py --quick     # 3 minutes in a new clone
.venv/bin/python tools/test_clone.py             # everything: about 15 minutes in a new clone
```

Install the programs of section 2 first, with the languages Swift, Julia and Rust (section 2.1).

Then try the simulation window (section 3.2).

Contents: [1. How DigRepo gets to GitHub](#1-how-digrepo-gets-to-github) · [2. Cloning and setting up](#2-cloning-and-setting-up) ·
[3. Testing a clone](#3-testing-a-clone) · [4. What has been tested so far](#4-what-has-been-tested-so-far) ·
[5. Known gaps](#5-known-gaps) · [6. Testing more completely](#6-testing-more-completely) · [7. Adding a test](#7-adding-a-test) ·
[8. What was repaired to get this far](#8-what-was-repaired-to-get-this-far)

**Words used here**

| Word | Meaning |
|---|---|
| source repository | where the work is done: std28_lib, SimLib, verilogParse, CarrySave, and the simulators in Swift (TwosCmplt), Julia (TwosCmpltLib) and Rust (TwosCmplt_Lib). DigRepo only receives copies |
| Arch Sim | a faster simulator of ours, which calculates the value of every bus once per clock period. It exists in four languages: Swift, Python, Julia and Rust. **Functional**: the values only. **Arch Sim + Timing**: also when each signal changes, how much time is left before each clock edge, and the power |
| clone | a copy of DigRepo made with `git clone` |
| test bench | a schematic, `TST_...`, that places a circuit and drives its inputs. They are in `std28_lib/km_tb_lib/sch` |
| cell models | the files that verilogParse makes from each cell's Verilog before a simulation. A new clone has none; they are built when first needed |
| recorder | a cell (`OUT_BUS24` and others) that writes a bus to a file, one line per clock period |
| expected values | the right recorder lines of a bench, calculated without the Verilog simulator, in `<bench>.expected.yml` |
| snapshot | one git commit that holds all of DigRepo's files but not DigRepo's own history |

## 1. How DigRepo gets to GitHub

The repository is `kwmartin/DigRepo` on GitHub. It has been public since December 2026: anyone can clone it.

**Never push DigRepo's branch `main`.** Its old commits contain `hello.py`, the key to the encrypted transistor models. Deleting the
file does not help, because git keeps every old version. GitHub therefore gets snapshots, which have only the current files.

**`tools/nightly.py` does steps 2 to 6 every night on g22** once its timer is installed (`docs/nightly.md`). In the daytime
`tools/publish.py` does them without the tests, from g22 or g23 (`docs/publish.md`). By hand, from the top folder of DigRepo on g22:

1. **Repair faults in the source repository** and commit there. A repair made in a copied folder is lost at the next update, and a commit
   hook refuses it.
2. **Update DigRepo:** `sync/sync.py` with `--dry-run` first, then without it. It copies the committed files, runs its tests and commits.
   How it works: `docs/sync.md`. The window that chooses the test benches: `docs/Help.md`.
3. **Make the snapshot.** Its parent is the previous snapshot, so that the push needs no force option:

   ```sh
   new=$(git commit-tree 'main^{tree}' -p refs/snapshots/github -m "DigRepo snapshot $(date +%F)")
   git update-ref refs/snapshots/github $new
   git diff --quiet $new main && echo "same files as main"
   ```

4. **Check that nothing secret is in it.** This must print nothing:

   ```sh
   git ls-tree -r --name-only refs/snapshots/github | grep -E '(^|/)(hello\.py|masterPw\.yaml|.*\.(pem|key|enc|mdl))$'
   ```

5. **Test a clone of the snapshot** (section 3) before it is pushed. `git clone` does not copy the snapshot, so fetch it:

   ```sh
   git init ~/DigRepo_test && cd ~/DigRepo_test
   git fetch /home/Dropbox/IC_Design/DigRepo refs/snapshots/github && git checkout -b main FETCH_HEAD
   ```

6. **Push it**, from g22 only:

   ```sh
   git push git@github.com:kwmartin/DigRepo.git refs/snapshots/github:refs/heads/main
   ```

Snapshots so far:

| Snapshot | Made on | DigRepo commit | What was new |
|---|---|---|---|
| `7ec736d` | 2026-12-23 | `2a380e7` | the first one |
| `6e987e8` | 2026-12-23 | `907dbfe` | `run_watch.py`, which SimLib's programs need to start |
| `90781ff` | 2026-12-23 | `963bc8a` | the Verilog programs work without the designer's folders |
| `33a3337` | 2026-12-23 | `1f01f67` | the simulation window works without the designer's folders |
| `b88c4d3` | 2026-12-23 | `396f407` | `tools/test_clone.py`, one command for all tests, and this document |
| `1d6699c` | 2026-12-24 | `4cf052b` | every simulation run writes a yml file with everything that matters in it; `TST_CMPLX_FLTR5` tested in under 2 minutes |
| `ea89b63` | 2026-12-24 | `13c9af1` | the simulators in Swift, Julia and Rust, with tests of Arch Sim; the dependency window shows the programs of all repositories and what has changed |

## 2. Cloning and setting up

**Needed first**, installed on the computer:

| Program | Version it was tested with |
|---|---|
| Ubuntu | 24.04 |
| Python, with its `venv` module (package `python3-venv`) | 3.12 |
| Xschem (schematic editor), with DigRepo's corrections | 3.4.8RC; section 2.2 |
| Icarus Verilog (`iverilog`, digital simulator) | 13.0; section 2.2 |
| NgSpice (transistor-level simulator) | 46; section 2.2 |
| `vppreproc` (prepares the Verilog for every simulation; package `libverilog-perl`) | the one of Ubuntu 24.04 |
| the library `libxcb-cursor` (needed to open the simulation window; package `libxcb-cursor0`) | the one of Ubuntu 24.04 |
| `vcd2fst` (makes waveform files smaller; package `gtkwave`) | the one of Ubuntu 24.04 |
| `xvfb-run` (a virtual screen, for drawing schematics without a window; package `xvfb`; needed by the test `carrysave/roundtrip`) | the one of Ubuntu 24.04 |
| Swift, Julia and Rust, for Arch Sim | section 2.1 |

The packages of this table, in one command (`setup.sh` checks them, and stops with this command if one is missing):

```sh
sudo apt install python3-venv libverilog-perl libxcb-cursor0 xvfb gtkwave
```

```sh
git clone https://github.com/kwmartin/DigRepo.git ~/DigRepo_test
cd ~/DigRepo_test
sh setup.sh
```

The files take about 350 MB. `setup.sh` makes the Python environment `.venv`, installs the packages listed in `requirements.txt` (this needs
the internet) and writes `xschem/xschemrc`, which tells Xschem where the clone's libraries are. If the clone is moved to
another folder, delete `.venv` and run `setup.sh` again.

Many documents of the copied folders write commands with `vy`, the project's Python. Type `. .venv/bin/activate` in the clone's top folder,
once in each new terminal; then `vy` is the clone's `.venv/bin/python` in every folder. (If you have an alias `vy` of your own, the alias is
used instead: `unalias vy` turns it off in that terminal.) `setup.sh` also tries to install `pycairo`, needed only to draw signal-flow graphs
with `carrysave/tools/sfg_draw.py`. It must be compiled; if that fails, `setup.sh` says what to install, and everything else works.

Everything the simulations write goes into the clone's folder `work`, which git ignores. The most useful places:

| Folder | Contents |
|---|---|
| `work/simulations` | Verilog test benches, waveform files, recorder files |
| `work/testbenches/<bench>` | the bench's netlists, settings and NgSpice results |

### 2.1 Swift, Julia and Rust

Arch Sim runs in the language that is chosen, so each language must be installed. It is the user's task to install them; `setup.sh` does not. A
language that is missing fails its tests; it is never replaced by another one without saying so. Python needs nothing more: it is in `.venv`.

| Language | Version it was tested with | Install |
|---|---|---|
| Swift | 6.2.1, exactly this one: the build command names it | swiftly, Swift's own installer |
| Julia | 1.13.4 (1.13 or newer) | juliaup, Julia's own installer |
| Rust | 1.100.1 (1.85 or newer) | rustup, Rust's own installer |

All three install into your home folder, without `sudo`, and need the internet. Open a new terminal after each installation, so that the
programs are found.

**Swift** (from https://www.swift.org/install/linux/):

```sh
cd /tmp
curl -O https://download.swift.org/swiftly/linux/swiftly-$(uname -m).tar.gz
tar zxf swiftly-$(uname -m).tar.gz
./swiftly init
swiftly install 6.2.1        # in a new terminal
```

`swiftly init` also installs the newest Swift, which is not used here. If Ubuntu packages are missing, it prints the `apt-get` command that installs them.

**Julia** (from https://julialang.org/install/):

```sh
curl -fsSL https://install.julialang.org | sh
juliaup add 1.13 && juliaup default 1.13        # in a new terminal
```

Then, once, from the clone's top folder, the two packages that the simulator uses (JSON and YAML; 22 s):

```sh
julia --project=twoscmplt_julia/archsim -e 'using Pkg; Pkg.instantiate()'
```

Optional: a prepared start file (323 MiB, made in about 2 minutes). Without it each start of Julia takes about 10 s longer:

```sh
cd twoscmplt_julia && julia --startup-file=no -t 2 archsim/build_sysimage.jl && cd ..
```

**Rust** (from https://rustup.rs/), with a linker from Ubuntu:

```sh
sudo apt install build-essential
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

**Check**, in a new terminal. Each line must print a version:

```sh
swiftly run swift --version +6.2.1
julia --version
cargo --version
```

The simulators are built by the first simulation that needs them: Swift in about 1.5 minutes (it downloads its packages first), Rust in about 4 s.

### 2.2 Xschem, NgSpice and Icarus Verilog

These three are built from their source files, because the packages of Ubuntu 24.04 are older than the versions DigRepo is tested with:

| Program | Used for | Tested with | In Ubuntu 24.04 |
|---|---|---|---|
| Xschem | drawing schematics, and making netlists from them | 3.4.8RC, commit `e21a076c` | 3.4.4 |
| NgSpice | transistor-level simulation | 46 | 42 |
| Icarus Verilog | digital simulation | 13.0 | 12.0 |

They are installed in `/usr/local`, which needs `sudo`. First the Ubuntu packages that the three builds need, and `vcd2fst` (in the package `gtkwave`):

```sh
sudo apt install build-essential git curl autoconf gperf flex bison gawk gtkwave xterm \
  libx11-dev libx11-xcb-dev libxrender-dev libxpm-dev libxaw7-dev libxext-dev libxmu-dev libxft-dev \
  libcairo2-dev libjpeg-dev libreadline-dev tcl8.6-dev tk8.6-dev
```

**Xschem** (its own instructions: https://xschem.sourceforge.io/stefan/xschem_man/install_xschem.html). If Ubuntu's Xschem is installed, remove
it first: `sudo apt purge xschem`. Clone DigRepo before this step, because the corrections are in its folder `verilogparse/xschem_patches`; if the
clone is not `~/DigRepo_test`, change that name in the fourth line:

```sh
cd /tmp
git clone https://github.com/StefanSchippers/xschem.git && cd xschem
git checkout e21a076c
git apply ~/DigRepo_test/verilogparse/xschem_patches/*.patch
./configure --prefix=/usr/local
make && sudo make install
```

**Do not leave out `git apply`.** The four corrections change how Xschem writes Verilog netlists. Without them, some schematics give netlists that
Icarus Verilog refuses, for example with `'D' has already been declared`. What each one does: `verilogparse/xschem_patches/README.md`.
A later update of Xschem needs them again.

**NgSpice** (from https://ngspice.sourceforge.io/download.html):

```sh
cd /tmp
curl -fL -o ngspice-46.tar.gz https://sourceforge.net/projects/ngspice/files/ng-spice-rework/old-releases/46/ngspice-46.tar.gz/download
tar xzf ngspice-46.tar.gz && mkdir ngspice-46/release && cd ngspice-46/release
../configure --prefix=/usr/local --with-x --enable-xspice --enable-osdi --enable-openmp --enable-cider --enable-predictor --disable-debug
make -j4 && sudo make install
```

`--enable-osdi` is necessary: it lets NgSpice load the compiled transistor models in DigRepo's folder `models`.

**Icarus Verilog** (from https://github.com/steveicarus/iverilog):

```sh
cd /tmp
git clone --depth 1 --branch v13_0 https://github.com/steveicarus/iverilog.git && cd iverilog
sh autoconf.sh
./configure --prefix=/usr/local
make -j4 && sudo make install
```

**Check**, in a new terminal. The lines must name 3.4.8RC, 46 and 13.0:

```sh
xschem --version | head -1
ngspice --version | sed -n 2p
iverilog -V | head -1
```

## 3. Testing a clone

Start with 3.1 and 3.2. All commands start from the clone's top folder.

### 3.1 One command for all tests

```sh
.venv/bin/python tools/test_clone.py
```

It runs the programs' own tests, simulates every bench that has expected values, simulates one bench with Arch Sim in all four languages
(section 3.7), compares the results, and ends with the number of tests that
passed, failed and were skipped. With `--quick` it simulates only one bench; with a name, such as `CORDIC`, it runs only the tests with that
name. More: `docs/test_clone.md`.

If a test fails, its line names the file that holds everything it printed.

### 3.2 A test bench in the window

```sh
cd simlib
../.venv/bin/python run_sim_ui.py TST_KM_COEFF_GEN6
```

1. Wait for the window. The first time a bench is opened, its cell models are built before the window appears: about 40 s for
   `TST_KM_COEFF_GEN6` and 105 s for `TST_CORDIC4`. Only the terminal shows the progress.
2. Choose **iVerilog** and press **Run Simulation**.
3. The waveform viewer opens. The simulation itself takes about 2 s for `TST_KM_COEFF_GEN6` and 11 s for `TST_CORDIC4`.

If a run is aborted, the reason is in `work/cnvrtViewDrw/review/SimError.md`.

### 3.3 Comparing with the expected values

From the clone's top folder; this simulates the bench again and compares it:

```sh
.venv/bin/python tools/test_clone.py TST_KM_COEFF_GEN6
```

It should print `TST_KM_COEFF_GEN6: 17085 of 17085 recorded values right`: 17 recorders × 1,005 checked periods.

DigRepo has 125 schematics in `std28_lib/km_tb_lib/sch`; 103 of them have input settings in `simlib/Testbenches`, and these 12 also have
expected values: `TST_CMPLX_FLTR3E`, `TST_CMPLX_FLTR5`, `TST_CMPLX_RSNTR5`,
`TST_KM_CMPLX_MULT4`, `TST_KM_COEFF_GEN6`, `TST_KM_COEFF_GEN7`, `TST_KM_COEFF_MULT5`, `TST_KM_CS_MULT4`, `TST_KM_REGS18`,
`TST_KM_REGS20`, `TST_KM_SCRMBLR`, `TST_LDI_RSNTR4`.

### 3.4 Several test benches without the window

```sh
cd simlib
../.venv/bin/python tools/iv_run.py TST_KM_COEFF_GEN6 TST_CORDIC4
```

This works for any bench, also one without expected values. It does the same work as Run Simulation and ends with `done, 2 ok, 0 failed`. "ok" means that the simulation ran without errors, not that the
results are right: that is what 3.3 checks.

### 3.5 A transistor-level simulation

Open a bench as in 3.2, but choose **Spice**. NgSpice uses the compiled transistor models in `models`. For most cell benches the inputs
must be entered first, with **Edit Inputs**, because DigRepo does not contain their transistor-level input settings (gap 4 in section 5).

### 3.6 Is it really the clone that is being tested?

On g22 and g23 a program that still names a folder such as `/home/martin/.xschem` finds it, and the test passes for the wrong reason. Ways to
avoid this, the best first:

1. **Another computer**, or another user account that cannot read the designer's folders. Nothing else is a complete test.
2. **Look at which files were opened.** After a run, this must print nothing except looks at the folder
   `/home/Dropbox/programming/Python/lib` itself, which are harmless:

   ```sh
   strace -f -e trace=%file -o /tmp/files.txt ../.venv/bin/python run_sim_ui.py TST_KM_COEFF_GEN6
   grep -E '"/home/(martin|Dropbox)' /tmp/files.txt | grep -v ENOENT | grep -v "$(cd .. && pwd)"
   ```

3. **Hide the folders from Python** by a small module that refuses them. The tests of section 4 were done this way. It does not
   cover Xschem, NgSpice or Icarus Verilog, so 2 was used together with it.

### 3.7 Arch Sim in Swift, Python, Julia and Rust

```sh
.venv/bin/python tools/test_clone.py arch_sim              # 8 runs: functional and timing, in 4 languages
.venv/bin/python tools/test_clone.py functional/julia      # only this one
```

`TST_KM_COEFF_GEN6` is simulated with the inputs of the iVerilog test: the path of their file is printed with each run. All languages must give the
same expected values as iVerilog, and the same timing and power reports as each other. How it is judged: `docs/test_clone.md`, section 2.2.

By hand, for any bench, with the results in `work/simulations/<bench>_arch.vcd` and `carrysave/out/tp/<bench>`:

```sh
cd carrysave
../.venv/bin/python tools/arch_run.py TST_KM_COEFF_GEN6 --mode timing --engine rust
```

In the window (section 3.2) the same is done by choosing **Arch Sim** or **Arch Sim + Timing** in place of iVerilog.

## 4. What has been tested so far

**On g23, on 2026-12-24**, in new clones set up with `setup.sh`, with the designer's folders present:

| Test | Result |
|---|---|
| `TST_KM_COEFF_GEN6`, Arch Sim, functional, in Swift, Python, Julia and Rust | in each language all 17,085 recorded values right |
| the same with timing | in each language 16,080 of 16,080 values right (one of the 17 recorders is not in the timed waveforms); timing and power reports equal; power 1276.308 µW |
| the same without Swift, Julia (its packages) and Rust | the 6 runs in these languages fail and say why; the 2 in Python pass |
| the 12 benches with expected values, iVerilog | all 71,852 recorded values right |
| `TST_CORDIC4` and `TST_CNTR8D`, iVerilog | run without errors |
| all program tests | all pass |

**On g22, on 2026-12-23**, in clones with an empty home folder and the designer's folders hidden from Python. **No test has been made
on another computer yet.**

| Test | Result |
|---|---|
| `setup.sh` | works |
| `TST_KM_COEFF_GEN6`, window, Icarus Verilog | all 17,085 recorded values right; the viewer opens |
| `TST_CORDIC4`, window, Icarus Verilog | waveforms of its two outputs identical to a run with the designer's own cell models; amplitude 0.999996 of full scale (2^23), largest phase error 7.4 × 10⁻⁷ radians |
| `TST_FADDRB_3X2`, window, NgSpice | output voltages identical to a run with the designer's own models, once its input settings had been copied from the designer's folder |
| the 12 benches with expected values, `tools/test_clone.py` | all 71,864 recorded values right |
| `TST_CORDIC4` and `TST_CNTR8D`, `tools/test_clone.py` | run without errors |
| test files of `simlib` (26) | all pass |
| test files of `verilogparse` (9) | all pass; `test_vcd_ensure.py` leaves out the comparison with `vcd_filter`, which a clone does not have |
| carrysave (3 programs), std28_lib (1 check), `sync` (2 test files), DigRepo's own tests | all pass |

## 5. Known gaps

| | Gap | Effect |
|---|---|---|
| 1 | `tools/testrun.py` looks for the tests of `simlib` and `verilogparse` in the designer's folders | on another computer it runs none of them and still ends without an error. Use `tools/test_clone.py` |
| 2 | `tools/testrun.py digrepo` cannot start the tests in `sync/tests` | use `tools/test_clone.py` |
| 3 | `carrysave/tools/arch_vectors.py`, which makes and compares expected values, names the designer's folders | it stops in a clone. `tools/test_clone.py` compares; new expected values are made in CarrySave itself |
| 4 | the transistor-level input settings of the benches are not in DigRepo | they must be entered by hand |
| 5 | `vcd_count`, `vcd_filter` (Rust programs) and the Swift program that simulates the Verilog of a bench (SimRun) are not in DigRepo | Count Power is off; large waveform files are converted slowly; choosing the simulator Swift in the window fails (Arch Sim in Swift works) |
| 6 | some CarrySave programs need Python packages that `requirements.txt` does not list (`ply`, PyQt6, cairo) | they do not start |
| 7 | a simulation rewrites comment lines (`// sch_path: ...`) in some files of `verilogparse/ver_lib` | `git status` lists them as changed. Arch Sim adds new folders in `simlib/dsp/ported` and `carrysave/dsp/ported` |
| 8 | a new clone saves every signal of a bench, because it has no saved preferences | large benches are slow in the window until signals are chosen: `TST_CMPLX_FLTR5` takes about 9 minutes. `tools/test_clone.py` saves only the clock: 107 s once the cell models exist (`docs/test_clone.md`, section 2.1) |
| 9 | about 30 Verilog files in `/home/martin/IC_Design/Verilog` hold cells that some older schematics use | those benches cannot be simulated in a clone |

## 6. Testing more completely

In this order, because each step makes the next one more useful:

1. **Test on another computer**: a new Ubuntu 24.04 machine, or a new user account on g23. This finds missing programs and
   packages that no test on g22 can find.
2. **Open and simulate all 103 benches that have input settings.** Even without expected values this finds missing cells and models (gap 9).
3. **Give more benches expected values.** Where there is no independent calculation, keep the verified output of a run on g22 as a reference.
   This shows that a clone behaves the same, not that the circuit is right.
4. **Add transistor-level tests.** Copy the input settings of a few benches into DigRepo and compare delays and voltages with stored values,
   within a stated tolerance, because NgSpice results can differ slightly between versions.
5. **Test the rest of the window:** Measure Power, Arch Sim from the window, the waveform editor, and the reports.
6. **Test CarrySave's main programs** (gap 6): the generation of schematics from YAML.
7. **Run it automatically**, for example every night in a new clone under a separate user account.

## 7. Adding a test

### 7.1 What is possible now

**A test of a program.** Put a file `tests/test_<name>.py` in the source repository SimLib or verilogParse. It must end with an error if
something is wrong. Name every folder relative to the test file, or through `local()` (`simlib/docs/folders.md`). After the next update of
DigRepo `tools/test_clone.py` finds it; nothing has to be registered.

**A new example with known answers.**

1. Make the bench's schematic in std28_lib (`km_tb_lib`), with recorders (`OUT_BUS24` and others) on the outputs to be checked, writing to
   `<bench>_0.dat`, `<bench>_1.dat` and so on.
2. Put its input settings in SimLib, `Testbenches/<bench>/VerilogSpecs/<bench>.yml`. The window writes them when the inputs are edited.
3. Put the expected values beside them, in `<bench>.expected.yml`:

   ```yaml
   cell: MY_CIRCUIT        # the circuit under test
   vectors: 3              # how many periods are checked
   lines: [2, 3, 4]        # which lines of the recorder file, counted from 0
   words:                  # one list for each recorder, in hexadecimal
   - ['000000', '00a1f3', '0143e6']      # <bench>_0.dat
   - ['7fffff', '7fff9c', '7ffe6f']      # <bench>_1.dat
   ```

   For a circuit described in YAML, CarrySave's `tools/arch_bench.py` does steps 1 to 3 and calculates the expected values. When they
   are typed by hand, keep the quotes: YAML would read `000000` as the number 0.
4. Commit in the source repositories, mark the bench **Include** in DigRepo's window (`docs/Help.md`), and update DigRepo. `tools/test_clone.py` then finds it by itself.

**An example without known answers.** Do steps 1, 2 and 4, and add the bench's name under `run_only` in `tools/test_clone.yaml`. The test then
says only that it runs.

### 7.2 What could still be made easier (not built yet)

- `tools/test_clone.py --accept <bench>` could store the output of a checked run as the expected values of a bench that has none.
- Transistor-level tests need stored voltages or delays and a tolerance, which could stand in `tools/test_clone.yaml`.

## 8. What was repaired to get this far

The programs were written for one computer, and named its folders. Repairs were made in the source repositories; the commits are named
there.

| Where | Repair |
|---|---|
| verilogParse `55898b0`, `0dc269d` | its own `import_lib.py`; no longer needs a settings file from the Swift project |
| verilogParse `e5419a6` | in a clone, everything it writes goes to `work`; the models of the sub-cells are built first |
| verilogParse `b903d4a` | `makeTB.py` no longer has fixed library folders; the recorders `OUT_BUS4`, `OUT_BUS8` and `OUT_BUS21` were added |
| verilogParse `7c4d281` | the waveform viewer and editor use the clone's SimLib |
| verilogParse `74e0ef5` | `makeTB.py` no longer gives a clone `REGS.v` and `rom_lu.v` from the designer's folder; `test_vcd_ensure.py` tests the conversion that a clone uses when `vcd_filter` is not there |
| SimLib `6dda870e` | `cell_inventory.py --help` works |
| SimLib `fefd9218` | folder names go through `lib/folders.py` (`simlib/docs/folders.md`); the window opens without the encrypted models and without `vcd_count` |
| DigRepo `ad54bba` | the sync copies the contents of a listed file that is only a link (`OUT_BUS20.v`, `OUT_BUS24.v`) |
| DigRepo's copy list | `import_lib.py`, `makeTB.py`, `wave_fft.py` and the recorders were added; `ver2Unified.py`, which is obsolete, was removed |
