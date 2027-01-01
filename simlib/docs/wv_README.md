# wv: a stand-alone waveform viewer

`wv` shows the waveforms of a finished simulation. It reads two kinds of file:

| File | Written by | What it holds |
|---|---|---|
| `.vcd` (value change dump) | iVerilog and other Verilog simulators | digital signals: each change and its time |
| `.raw` | ngspice, from a transient (`.tran`) analysis | voltages and currents against time |

It simulates nothing, needs no other file, and writes nothing beside your waveform file.

- [1. Install](#1-install)
- [2. Start](#2-start)
- [3. Tutorial: the digital sample](#3-tutorial-the-digital-sample)
- [4. Tutorial: the analog sample](#4-tutorial-the-analog-sample)
- [5. Adding signals](#5-adding-signals)
- [6. Saving and printing](#6-saving-and-printing)
- [7. All keys and mouse actions](#7-all-keys-and-mouse-actions)
- [8. The menus](#8-the-menus)
- [9. The clock period](#9-the-clock-period)
- [10. If something goes wrong](#10-if-something-goes-wrong)
- [11. What is in the folder](#11-what-is-in-the-folder)

## 1. Install

Unpack the archive in any folder. Nothing else has to be installed:

    tar xzf wv.tar.gz
    cd wv
    ./wv samples/counter.vcd

A window with four signals opens. To type only `wv` from any folder, add this line to `~/.bash_aliases` or `~/.bashrc`, with your own path:

    alias wv='/path/to/wv/wv'

It needs 64-bit Intel or AMD Linux with a desktop, and glibc 2.34 or newer. glibc is the system's C library; `ldd --version` shows yours.
Ubuntu 22.04 and later have it. To remove the viewer, delete the folder.

## 2. Start

| Type | What happens |
|---|---|
| `./wv FILE.vcd` or `./wv FILE.raw` | opens the file |
| `./wv` | asks for a file |
| `./wv FILE.vcd --per 500` | uses a clock period of 500 ps instead of the one found in the file |
| `./wv --help` | lists the options and the main keys |

In the window, **F1** opens this guide and **F2** shows or hides the key shortcuts.

## 3. Tutorial: the digital sample

`samples/counter.vcd` is a 4-bit counter and an 8-bit sine generator, simulated for 100 clock periods of 1000 ps.
The circuit is in `samples/counter.v`.

1. **Open it:** `./wv samples/counter.vcd`. Four rows appear: `CLK`, `CNT`, `INIT` and `SINE`. The status line at the bottom says
   `Clock TB_COUNTER.CLK, period 1000 ps`. The axis counts clock periods and shows the first 10.
2. **Unknown values.** `CNT` and `SINE` are red at the start: they are unknown (X) until the first rising edge of `CLK`. At 0.54 they become 0:
   the edge is at 0.5, and the flip-flops need 40 ps, which is 0.04 period.
3. **Counting.** `INIT` falls at 2.1. From 2.54 on, `CNT` counts 1, 2, 3, ...
4. **Zoom:** hold Ctrl and turn the mouse wheel over 2.5. **Ctrl+B** goes back a step; **Ctrl+F** shows 0 to 10 again. Drag the waveforms
   sideways to move in time.
5. **Go to a time:** press **Ctrl+G** and type `17`. `CNT` goes from 0xf to 0x0 at 17.54.
6. **Real time:** press **U**. The axis changes to nanoseconds, and `CNT` now returns to 0 at 17.54 ns. Press **U** again for periods.
7. **Another number format:** right-click the waveform of `SINE` and choose **Signed Decimal**.
8. **Draw a bus as a curve:** right-click `SINE` and choose **Show as analog curve (signed)**. A sine appears below. Zoom out with Ctrl+wheel:
   one cycle takes 32 periods, and it runs from -100 to 100.
9. **Measure:** press **Shift+M** and drag in the digital waveforms from one rising edge of `CLK` to the next. The status line shows the time between them and its
   inverse, about 1 ns and 1 GHz. **Shift+M** again ends it.
10. **Add a signal from inside the circuit:** press **Ctrl+L**, type `next` and press Enter. `NEXT`, the output of the adder, appears: always one more than
    `CNT`, and 60 ps later.
11. **Save a picture:** press **Ctrl+S**, choose the type PNG, and give a name.
12. **Spectrum:** choose **Waves → FFT…**, take `SINE` as the real part, and press **Plot**. The highest line is at F = ±0.03125 (1/32: one
    cycle in 32 samples).

## 4. Tutorial: the analog sample

`samples/inverter.raw` is a CMOS inverter at 1.8 V that charges and discharges a 50 fF load, simulated by ngspice for 12 ns. The circuit is in
`samples/inverter.sp`; its transistor models are made-up textbook ones.

1. **Open it:** `./wv samples/inverter.raw`. There are two graphs:
   - **Voltages**: `v(in)`, `v(out)` and the supply `v(vdd)`, 0 to 1.8 V
   - **Currents**: `i(vdd)` from the supply and `i(vload)` into the load, up to about 1.15 mA
2. **Zoom in on one edge:** hold **Z** and drag a rectangle around the first fall of `v(out)`, near 0.55 ns. Both graphs follow in time. **Ctrl+B** goes
   back.
3. **Measure the delay:** press **M** and click where `v(in)` crosses 0.9 V (0.525 ns). Press **M** again and click where `v(out)` crosses 0.9 V
   (0.579 ns). The line under the graph shows both times and their difference, about 54 ps. **Ctrl+M** removes the last marker.
4. **Compare current and voltage:** when `v(out)` falls, `i(vload)` is negative: the load is discharged. When it rises, near 1.55 ns, the current is
   positive and `i(vdd)` shows a spike of the same size. ngspice counts a current out of a supply's + terminal as negative.
5. **One graph alone:** double-click the signal names of **Currents**: that graph fills the window. Double-click again to get both back.
6. **Save:** **Ctrl+S**, as PDF, PNG or JPG.

## 5. Adding signals

**Ctrl+L** lists every signal of the file that is not shown yet.

- Type words in any order to shorten the list: `data dut` finds `TB.DUT.DATA_7`. Capital letters make no difference.
- Enter adds the first match. Ctrl+click or Shift+click chooses several; then press **Add**.

A VCD opens with the signals of its highest level, as a rule the test bench's own. A raw file with up to 32 signals opens with all of them;
a larger one opens with this list. Names inside a circuit contain the path to them, for example `TB_COUNTER.DUT.NEXT`.

To remove a row of a VCD: click its name and press Delete; **Ctrl+Z** brings it back. In a raw file: right-click the name.

## 6. Saving and printing

**Ctrl+S** (File → Save As) writes what the window shows, at the present zoom, on a white background:

| Type | Use |
|---|---|
| PDF | documents and printing: one landscape page, 600 dots per inch |
| PNG | web pages and slides: sharp lines, small file |
| JPG | where PNG is not accepted |

Choose the type in the dialog, or type a name that ends in `.pdf`, `.png`, `.jpg` or `.jpeg`. PNG and JPG have twice the window's dots in each direction, so a
larger window gives a larger picture. Hidden graphs are left out. **Ctrl+P** prints.

## 7. All keys and mouse actions

In both windows:

| Key | Action |
|---|---|
| F1 / F2 | this guide / show or hide the key shortcuts |
| Ctrl+L | add signals |
| Ctrl+O | open another file, in a new window |
| Ctrl+S / Ctrl+P | save as PDF, PNG or JPG / print |
| Ctrl+W | close |
| Ctrl+wheel | zoom in time, at the mouse |
| drag | move in time |
| Ctrl+F | first view: 10 periods (VCD), 20 periods (raw) |
| Ctrl+B | back to the view before |
| Ctrl+0 | go to time 0 |
| Ctrl+G | go to a time, for example `1.5 ns` |
| M, then click | set a marker; further ones show the time between them |
| Ctrl+M | remove the last marker |
| Shift+M, then drag | measure the time between two points; Shift+M or Esc ends it |
| click, Shift+click a name | select signals (drawn thicker) |
| drag a name up or down | change the order |

Only in graphs (raw files, and buses drawn as curves):

| Key | Action |
|---|---|
| Z + drag | zoom to a rectangle |
| Ctrl+Alt+wheel | zoom in height |
| Shift+Ctrl+wheel | zoom in time and height |
| Ctrl+N | show 2 clock periods |
| double-click the names | this graph alone / all graphs |
| Shift+double-click the names | hide the graph |
| Ctrl+drag a name | copy the signal to another graph |
| right-click | delete a signal or the graph |

Only for digital rows (VCD):

| Key | Action |
|---|---|
| U, or a click on the time axis | periods / real time |
| B | short names (`CLK`) / names with their path |
| Ctrl+Up / Ctrl+Down | move the selected rows |
| Delete, Ctrl+Z, Ctrl+Y | remove rows, undo, redo |
| right-click a bus | hex, decimal, signed decimal, binary; its single bits; as a curve; FFT |
| drag a marker's line | move the marker |

White dots in a bus mean that its value does not fit: zoom in to read it. Red means unknown (X), yellow not driven (Z).

## 8. The menus

| Menu | What it has |
|---|---|
| File | Open, Save As, Print, Close |
| Zoom | the zoom keys of section 7 |
| Waves | Add Signals, markers, measuring; for a VCD also FFT, the unit of the axis and Show All Hidden Subplots |
| Help | User Guide and Tutorial (this text), All Functions of This Window (the full manual of this kind of window), Key Shortcuts, About |

"All Functions of This Window" also describes the Sim UI, a simulation program that uses the same windows. It is not part of this package.

## 9. The clock period

The period sets the grid and the unit of the axis. It never moves a signal: changes are drawn at their exact times.

For a VCD it is found in the file: the time between rising edges of the signal called CLK, CK or CLOCK. Without a clock it is the
usual time between changes of the test bench's inputs, and if they do not change, 1000 ps. The status line says which was used.
For a raw file it is 1 ns. `--per` sets it by hand, in ps.

## 10. If something goes wrong

| What you see | What to do |
|---|---|
| no window, and a message about `xcb` or `libxcb-cursor` | install the system package `libxcb-cursor0` (Debian, Ubuntu) or `xcb-util-cursor` (Fedora, RHEL) |
| `GLIBC_2.34 not found` | the system is too old for this package |
| `could not connect to display` | start it in a desktop session, or through `ssh -X` |
| "not a complete VCD file" | the simulation stopped before it had written the list of signals |
| "has no time axis" | the raw file is from a DC or AC analysis; only transient results can be shown |
| the grid does not fit the clock | give the period with `--per` |
| a large file opens slowly | expect about 4 s for each GB of VCD |
| "Waveforms may be out of date" | the file was changed after it was opened: open it again |

Window sizes are remembered in `~/.config`.

## 11. What is in the folder

| Name | What it is |
|---|---|
| `wv` | the command |
| `README.md` | this guide |
| `PACKAGE` | the date and version of this package |
| `samples/` | the two sample files and their circuits |
| `simlib/`, `verilogParse/`, `bin/` | the viewer's programs |
| `python/`, `extra/` | Python, Qt (the window library) and the other libraries used |
| `licences/` and `python/lib/python3.12/site-packages/*.dist-info` | the libraries' licences |
