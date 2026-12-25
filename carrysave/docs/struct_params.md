# Parameters of Struct netlists: `lib/struct_params.py`

How one netlist file serves for several sizes or constants of a circuit. A **Struct netlist** is the YAML file that describes a circuit as
instances of library cells and their connections (defined in `docs/Struct.md`).

- [How to run it](#how-to-run-it)

1. [The idea in short](#1-the-idea-in-short)
2. [Writing a netlist with parameters](#2-writing-a-netlist-with-parameters)
3. [What stops a program](#3-what-stops-a-program)
4. [What every subroutine does](#4-what-every-subroutine-does)
5. [Stepping through the example](#5-stepping-through-the-example)
6. [Limits](#6-limits)
7. [The trial and its check](#7-the-trial-and-its-check)
8. [Words](#8-words)

The example used everywhere is `dsp/params/km_regs.yml`, a register of W bits, made 24 bits wide.

There is no line-by-line part: the program is short, does no arithmetic beyond `+ - * /`, and section 4 covers each subroutine.

## How to run it

Normally you do not run it: `Struct` (`lib/arch_netlist.py`) calls it whenever it reads a netlist. From the CarrySave folder (`vy` is the
project's Python; `docs/README.md` says how to get it):

| Command | What it does |
|---|---|
| `vy tools/sim_struct.py dsp/params/km_regs.yml --param W=24 --stim STIMULUS.yml` | simulates the register with 24 bits |
| `vy lib/struct_params.py dsp/params/km_regs.yml W=24` | only writes the 24-bit netlist, and prints where it is |
| `vy lib/struct_params.py dsp/params/km_regs.yml W=24 --debug` | the same in Python's debugger, stopped at the first line of `expand` |
| `vy tools/struct_params_check.py` | the check of section 7 |

In Python: `Struct('dsp/params/km_regs.yml', params={'W': 24})`.

## 1. The idea in short

You would expect the simulator to work with the parameters. It never sees them. **Before anything reads the netlist, it is written out as an
ordinary netlist with fixed numbers**, one file per set of values, and that file is read instead.

| Step | What happens | Example |
|---|---|---|
| 1 | Does the netlist, or a file below it, have parameters? If not, it is used as it is | `km_regs.yml` has `params: {W: 20}` |
| 2 | Take the default values, replaced by the given ones | W = 20, replaced by 24 |
| 3 | Replace every `${...}` by its number | `width: "${W}"` becomes 24, `DX[${W-1}:0]` becomes `DX[23:0]` |
| 4 | Do the same for each cell that has its own file, with the values of its instance | none here; `dsp/params/regs_20_24.yml` has two |
| 5 | Name the circuit after its values and write it | `out/struct_expanded/eb818015/KM_REGS__W24.yml` |

`eb818015` stands for the folder the netlist is in (the first 8 digits of the SHA-256 checksum of its path), so that two netlists of the same
name in different folders do not overwrite each other. The first lines of the written file name its source and the values.

**Why this way?** Four simulators (Python, Swift, Julia, Rust), the timing and power programs and the schematic generator read these netlists.
With parameters inside the simulators, each would need the same change, and each could get it wrong. This way none of them changes, and what
was simulated can be looked at in a file.

## 2. Writing a netlist with parameters

In the circuit, `params:` gives each name and its default value:

```yaml
block: {name: KM_REGS}
params: {W: 20}
inputs:
  - {name: IN_, width: "${W}"}
instances:
  - {name: "DX[${W-1}:0]", cell: DX_4X2, pins: {D: "IN_[${W-1}:0]", ...}}
```

In a circuit that uses it, an instance gives its own values. Without them the defaults hold:

```yaml
cells:
  KM_REGS: {file: km_regs.yml, state: true}
instances:
  - {name: RA, cell: KM_REGS, pins: {...}}                        # 20 bits
  - {name: RB, cell: KM_REGS, params: {W: 24}, pins: {...}}       # 24 bits
```

An instance's value can depend on the parameters of the circuit it is in: `params: {W: "${W+4}"}`.

Inside `${...}`:

| Allowed | Example | With W = 24 |
|---|---|---|
| whole numbers, parameter names, `+ - *` and brackets | `${2*(W-1)}` | 46 |
| `/`, only when it leaves no remainder | `${W/2}` | 12 |
| `bit(V, k)`: bit k of V, bit 0 being the lowest | `${bit(W, 3)}` | 1 (24 = 11000 in binary) |

- `${...}` may stand in any text of the netlist: widths, names, pins, and also the cell of an instance. `dsp/params/const24.yml` uses that:
  `cell: "TIE${bit(VALUE, 5)}"` is `TIE1` (tied high) or `TIE0` (tied low).
- A text with `${...}` is written in quotation marks, because YAML gives `{` a meaning of its own.
- `${i}` keeps its old meaning, the number of the instance within an array, and is filled in later by `Struct`. It stands alone:
  `D[${i}+${W}]`, not `D[${i+W}]`.
- Values are whole numbers. YAML also reads hexadecimal: `params: {VALUE: 0x7ff5fe}`.

## 3. What stops a program

The message names the file and the instance:

- an instance gives a parameter that the circuit does not have, or a cell without a file of its own gets one;
- a value that is not a whole number, a division that leaves a remainder, a width below 1;
- `${...}` with a name that is no parameter, or with anything not in the table above;
- **an entry that no program reads, in any netlist, with or without parameters**, for example `parms:` instead of `params:`. Until 2026-12-25 such
  an entry was ignored without a message. The entries that exist are listed in `KNOWN`; a program that needs a new one adds it there;
- **two instances with the same name, and a flip-flop or register without `state: true`, in any netlist.** Both gave wrong values without a
  message until 2026-12-25. A recorder (model `rec`) may do without `state`.

## 4. What every subroutine does

- `read`: a netlist file as Python data, read again only when the file has changed.
- `check_entries`: stops at an entry that is not in `KNOWN`. Its inner part `one` checks one dictionary.
- `check_circuit`: stops at two instances with one name and at a storage model without `state: true`. It looks at the netlist after the numbers are
  filled in, because parameters can also make two names equal.
- `number`: the value of the inside of one `${...}`. Python's own parser (`ast`) splits the text, and the inner part `val` accepts only what
  section 2 allows, so no Python code from a netlist is ever run.
- `fill`: replaces every `${...}` in a text, a list or a dictionary, and leaves `${i}`.
- `values_of`: the default values replaced by the given ones, after checking names and values.
- `all_values`: the same for a file; `tools/sim_struct.py` writes it into the yml file of the run.
- `uses_params`: whether a netlist, or any file below it, has parameters. The answer is kept until the file changes.
- `text_of`: the finished netlist as text, one line for each port, cell and instance. This is the form the Rust reader accepts.
- `expand`: the steps 2 to 5 of section 1. For a cell with a file it calls itself. An instance with parameters gets a cell of its own for each set
  of values (`KM_REGS__W20`, `KM_REGS__W24`), whose pins come from its file, not from a symbol, since a symbol has fixed widths. The file is
  written only when its text has changed.
- `resolve`: what `Struct` calls. It returns the netlist itself when there are no parameters, else the file from `expand`.
- `files_of`: a netlist and all files below it, for the yml file of a run.
- `given_values`: `W=24`, as typed in a terminal, as a number with its name.
- `main`: the command of "How to run it".

## 5. Stepping through the example

    vy lib/struct_params.py dsp/params/km_regs.yml W=24 --debug

| Type | You should see |
|---|---|
| `tbreak 174` then `c` | the line that adds the values to the circuit's name (`tbreak` stops once at that line, `c` runs up to it) |
| `p values` | `{'W': 24}` |
| `p new["inputs"][2]` | `{'name': 'IN_', 'width': 24}`; in the file it is `"${W}"` |
| `tbreak 180` then `c` | the first instance, its `${...}` already replaced |
| `p row` | `CKBFR`, the clock buffer |
| `c` | the path of the written file |

## 6. Limits

- **Schematics and Verilog have no such parameters.** A drawn circuit still needs one cell and one symbol for each size. If the size is in the
  symbol's name, a cell entry can say so: `sym: "km_lib/sym/KM_REGS${W}.sym"`.
- `tools/port_bench.py` (Verilog to Struct) writes netlists with fixed numbers, as before.
- A number of instances is chosen with an array, `DX[${W-1}:0]`. There is no way to leave an instance out or to repeat a group of instances.

## 7. The trial and its check

Three circuits in `dsp/params/` do the work of 36 existing netlists. No existing netlist was replaced.

| Circuit | Fixed numbers | With parameters |
|---|---|---|
| the two tables of 16 constants of TST_CORDIC4 | 34 files, 1,198 lines: 32 words `dsp/ported/tst_cordic4/wrd24_*.yml` (1,088 lines) and 2 tables (110) | 3 files, 115 lines: `const24.yml` (35) and `coeffs_x0c24.yml`, `coeffs_y0c24.yml` (40 each) |
| a register of 20 and of 24 bits | 2 files, 81 lines: `dsp/cmplx/km_regs20.yml` (40), `dsp/params/fixed/km_regs24.yml` (41, made from the Verilog module for this check) | 1 file, 20 lines: `km_regs.yml` |

`vy tools/struct_params_check.py` (settings `tools/struct_params_check.yaml`; 3 s) simulates each pair on 200 periods of random inputs in all four languages and
compares every net, then tries ten mistakes that must stop. It must end with `0 wrong`.

## 8. Words

| Word | Meaning |
|---|---|
| parameter | a name in a circuit that stands for a whole number, with a default value |
| instance | one use of a cell in a circuit |
| instance array | several equal instances written as one, `DX[23:0]` |
| expand | write a netlist with parameters out as an ordinary one |
| checksum (SHA-256) | a number calculated from a text; a different text gives a different number |
