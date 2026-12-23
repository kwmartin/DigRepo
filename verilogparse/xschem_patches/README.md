# Local patches to xschem

Each `*.patch` here is one change to the xschem sources
(the clone `/home/martin/IC_Design/Xschem/xschem`, from https://github.com/StefanSchippers/xschem).
Each patch is self-contained: its header says what it fixes and why. It applies with `git apply FILE`
or `patch -p1 < FILE` in the xschem source tree. To report it upstream, see "Sending it upstream" below.

## Updating xschem (instead of a plain `git pull`)

One line, from any directory, on g22 and on g23 (alias `xsup` in ~/.bash_aliases):

    xsup

It runs `/home/martin/.xschem/verilogParse/xschem_patches/update_xschem.sh`, which:
1. takes the patches out, runs `git pull`, and puts them back;
2. builds as in the clone's README_KM (`./configure --debug --prefix=/usr/local`, `make`);
3. installs with **umask 022**: `sudo sh -c 'umask 022; make install'`. Your umask 027 would otherwise make
   the installed files root-only. That is why README_KM needed `ssu` and the chmods, and why
   `/usr/local/share/man/man1/xschem.1` was unreadable;
4. as root, sets every installed folder to 755 and file to 644, keeping executable bits
   (`chmod -R u=rwX,go=rX`), and the binary to 755. This replaces README_KM's `ssu` + `find` steps;
5. checks the result:
   - every installed file is readable;
   - the installed awk files are the patched ones;
   - a batch Verilog netlist of TST_MX_16X16C has 16 distinct ports `D15_` … `D0_`.
   - `upstream/two_d_top.sch`, netlisted with xschem's own xschemrc, has ports `D1_`, `D0_` and
     connections `.D1_( D1_[3:0] )`, `.D0_( D0_[3:0] )`;
   - KM_COEFF_MUX1 keeps its range-first port packed (`input wire [15:0][23:0] D`) while the
     KM_MX_16X24 inside it has 16 ports `D15_` … `D0_`.

It does not ask for a password: on g22 and g23, `/etc/sudoers` lets you run sudo without one
(NOPASSWD), so the install steps run as root unattended. This is also why run_sim_ui can run `xsup`
in its own window.

**Never update with a plain `git pull` and `make install`** (as on 2026-11-18). A pull over the
patched clone stops on the local change; resetting the clone to get past that throws the patch away,
and the build then installs an unpatched xschem with no warning. Two-index Verilog names break again
(duplicate `D` ports). `xsup` takes the patches out and puts them back for you, and checks the result.
- `--no-pull`: re-apply and re-install without pulling.
- `--no-install`: only update the sources.
- If upstream has taken a patch, the script says so and skips it. Move that patch out of this folder.
- If a patch no longer applies, the script stops before building, with the clone as pulled and the
  old xschem still installed (it keeps working). Ask Claude to redo the patch against the new
  verilog.awk: the old version goes to `superseded/`, the new one is tested on the reproducer, the
  std28_lib regression and the checks below, then you run `xsup` again. This happened on 2026-11-18
  (upstream 5ed6228b rewrote the 2-D handling; version 3 of the patch).
- For a test without root: `XSCHEM_SRC=<scratch clone> XSCHEM_PREFIX=<scratch dir> SUDO= xsup`.

## Knowing when there is an update

`check_xschem_updates.sh` runs `git fetch` in the clone and prints one line: `xschem: up to date`, or
`xschem: N new upstream commits ...: run xsup`. It never pulls, builds or installs. It runs in two places:
- **devsync** runs it on both machines, at the end of every run (devsync.yaml `xschem_check`,
  DEV_PROCESS.md 2.4);
- **a daily systemd user timer** runs it with `--notify`, which shows a desktop notification when there
  are new commits.

### The daily timer: a daily job without cron

systemd can run jobs for your own login, with no root and no crontab. A job is two small files
in `~/.config/systemd/user/`:
- `xschem-update-check.service` says **what** to run. Here that is `check_xschem_updates.sh --notify`,
  run once (`Type=oneshot`). `SuccessExitStatus=10` tells systemd that "new commits found" is not a
  failure.
- `xschem-update-check.timer` says **when**: `OnCalendar=*-*-* 09:00:00` (every day at 09:00),
  `RandomizedDelaySec=10min`, and `Persistent=true`. Persistent means that if the machine was off, or
  you weren't logged in at 09:00, the job runs at your next login. Cron would just skip that day.
- The timer is started by name (`systemctl --user enable --now xschem-update-check.timer`), and
  `WantedBy=timers.target` starts it again at every login.

The copies in git are in `systemd/` beside this file. `install_timer.sh` copies them into
`~/.config/systemd/user/`, checks them (`systemd-analyze --user verify`), reloads systemd and starts the
timer. Run it once on each machine, and again after changing the files. The commands, one line each:

    /home/martin/.xschem/verilogParse/xschem_patches/install_timer.sh            # install or update
    systemctl --user list-timers                                                 # when it runs next, and last
    systemctl --user start xschem-update-check.service                           # run the check now
    journalctl --user -u xschem-update-check -n 5                                # its last output lines
    /home/martin/.xschem/verilogParse/xschem_patches/install_timer.sh --remove   # stop it; files to ~/leftovers-<date>/

Your user systemd runs only while you are logged in (`loginctl` Linger=no), which is fine for a
notification. The same pattern works for any other daily job: copy the two files, change `ExecStart=` and
`OnCalendar=`.

## verilog_nd_names.patch (2026-11-18, version 3)

A 2-D bus can be drawn two ways; xschem and SPICE accept both, Verilog needs a choice:

| drawn as | example | upstream xschem (5ed6228b, 2026-11-17) | with this patch |
|---|---|---|---|
| range first, one pin or label | `C[15:0][23:0]` (KM_COEFF_GEN2, KM_COEFF_MUX1) | packed 2-D port `[15:0][23:0] C`: correct | unchanged |
| index first, one pin or label per row | `D[15][23:0]` … `D[0][23:0]` (KM_MX_16X16B/C, KM_MX_16X24) | `[15][23:0] D` sixteen times: iverilog stops, `'D' has already been declared` | `D15_[23:0]` … `D0_[23:0]` |

- **The fix:** for buses drawn index first, every index except the last is folded into the name:
  `D[15][23:0]` → `D15_[23:0]`, `D[15][7]` → `D15_[7]`, `A[1][2][3:0]` → `A1_2_[3:0]`. So in Verilog,
  in the test-bench signals and in the waveforms these inputs are `D15_` … `D0_`. The schematic keeps
  its 2-D names.
- **Per module:** a first pass over xschem's raw netlist records which buses of which module are drawn
  index first. Only those are folded, so the bits `D[15][23]` of a range-first bus stay as upstream
  writes them. On an instance line the pin names are folded with the placed cell's buses and the nets
  with the current module's (KM_COEFF_MUX1's packed `D` feeds KM_MX_16X24's `D15_` … pins).
- **Both styles on one net** (KM_CS_MULT1's `V[4][23:0]` … and `V[4:0][23:0]`): drawn index first
  somewhere, so it becomes `V4_` … `V0_` (upstream gives one invalid `wire [4][23:0] V`).
- **Checked (2026-11-18):** 55 std28_lib schematics netlisted with upstream's awk and with version 3:
  46 identical (every range-first cell among them), 9 differ only in index-first names. The issue's
  reproducer, KM_COEFF_MUX1, KM_COEFF_GEN2 and TST_MX_16X16C compile with iverilog (after
  parse_verilog's text fixes) with no message other than the known `VDD,VSS` bundle warnings.
- Older versions are in `superseded/`: version 1 (2026-11-15) missed instance lines read with
  `getline`; version 2 folded every two-index name, so it would also break upstream's packed
  range-first buses, and no longer applies to the new verilog.awk.

### Sending it upstream

xschem's `CONTRIBUTING_AI_POLICY.md` (in the clone) does not accept pull requests made mainly of
AI-generated code, and asks every contribution to disclose AI use. This patch was written with Claude.
So it goes as an **issue** (a bug report with the cause and a suggested fix) for Stefan Schippers to
implement his own way, not as a pull request. Everything is in `upstream/`:
- `issue.md`: the title (first line) and the body: summary, how to reproduce, xschem's current output, the
  cause, the suggested fix with the output it gives, the patch as a diff block, and the AI disclosure;
- `two_d_names.zip`: the reproducer (`two_d_top.sch`, `two_d_cell.sch`, `two_d_cell.sym`; xschem's own
  `devices/` symbols only). The same files are beside it, and `xsup` netlists `two_d_top.sch` as its last
  check.

To post it:
1. Open github.com/StefanSchippers/xschem/issues/new in the browser.
2. Copy the first line of `issue.md` into the title field.
3. Paste the rest of `issue.md` into the body.
4. Drag `two_d_names.zip` into the body box, then click "Submit new issue".

## verilog_port_slice.patch (2026-11-18, version 1)

A pin can be a slice of a wider net. In KM_CS_MULT1 the output pins `S[23:0]` and `C[23:0]` sit on
the 25-bit nets `S[24:0]` and `C[24:0]` that adder CSA5 drives; bit 24 stays inside the cell. SPICE
netlists this correctly. In Verilog, upstream xschem declares bit 24 a second time under the port's name:

    output wire [23:0] S,      // the pin
    wire [24:24] S ;           // bit 24, from CSA5's net S[24:0]

and iverilog stops: `'S' has already been declared in this scope`.

- **The fix:** each bit outside the pin's range gets its own name, base `_` index: `S[24]` → `S_24`,
  `C[24]` → `C_24` (designer, 2026-11-18). Bits inside the range keep the port's name, so CSA5 is
  connected as `{ S_24, S[23], …, S[0] }`. If `S_24` is already a name in the cell, `_` is appended.
- **Where:** a first pass over xschem's raw netlist (`find_port_slices`) finds, per module, the
  internal signals with a port's name and an index outside the port's range. They are renamed in the
  signal list, in primitive pin lists, and in instance connections.
- **Independent of verilog_nd_names.patch:** the two patches change different lines; each applies,
  and can be taken out, with or without the other.
- **Checked (2026-11-18):** 193 std28_lib schematics (every cell whose ver_lib netlist is generated,
  plus CX_CSA2MB, KM_INTGR_LGC5, KM_CNST_VLT4), version 3 alone vs version 3 + this patch: 186
  identical, 7 differ only in these names. KM_CS_MULT1, KM_COEFF_MULT3 and CX_CSA2MB now compile with
  iverilog. `xsup` checks `upstream/slice_top.sch` and KM_CS_MULT1.
- **Not handled here** (different faults, in the drawings): KM_CNST_VLT4 has two pins named RH
  (`RH[4]`, `RH[1:2]`); KM_MX_4X24's symbol pin is `O[23:0]` but its schematic pin `O[19:0]` (a
  Viewdraw error, listed in std28_lib/merge/viewdraw_changes_required.md); M2M_ROM_DCDR uses names
  with an index in the middle (`O[171]_3`).
- **Upstream:** `upstream/issue_port_slice.md` and `upstream/port_slice.zip` (reproducer
  `slice_top.sch`, `slice_cell.sch`, `slice_cell.sym`; xschem's own `devices/` only), posted the same
  way as the 2-D name issue (see "Sending it upstream" above).

## verilog_spice_numbers.patch (2026-11-18, version 1)

xschem's Verilog netlister converts SPICE numbers in instance parameters (`get_number()` in
`src/verilog.awk`), e.g. a resistor's `VALUE`. It looked for a suffix letter anywhere in the string, in a
fixed order, and its milli rule needed two more characters after the `M`:

| value | upstream | with the patch (as SPICE reads it) |
|---|---|---|
| `1M` (TST_COEFF_GEN's RVDD, 1 milliohm) | 1 | 0.001 |
| `1mA` | 1e-18 | 0.001 |
| `5MA` | 5e-18 | 0.005 |
| `1MIL` | 0.001 | 2.54e-05 |
| `1MEG`, `2.2K`, `10u`, `100f`, `3e-3`, `47` | right | unchanged |

- **The fix:** read the number, then the scale suffix right after it (`MEG`, `MIL`, `T`, `G`, `K`, `M`, `U`,
  `N`, `P`, `F`, `A`), and ignore any letters after that (units), as SPICE does.
- **Checked (2026-11-18):** 193 std28_lib schematics netlist byte-identically except TST_COEFF_GEN
  (`.VALUE ( 1 )` -> `.VALUE ( 0.001 )`); the three patches apply and come out independently. `xsup` checks
  that the installed `get_number()` gives `1M` -> 0.001, `1MEG` -> 1000000, `5mA` -> 0.005, `2.2K` -> 2200.
- **Upstream:** `upstream/issue_spice_numbers.md` (no attachment needed: the issue shows the function's
  results directly).

## verilog_wide_array_pins.patch (2026-11-19, version 1)

A symbol netlisted by its `verilog_format` (std28_lib's cells: `@MODEL #( ... ) @name ( @pinlist );`) and
placed as an instance array (`name=RG[23:0]`) gave each instance **one** net of each pin's net list, in
turn. For a pin wider than one bit, such as the power bundle `VDD,VSS`, the instances got VDD, VSS, VDD, ...
(KM_RG24: `RG_23 ( ..., VDD )`, `RG_22 ( ..., VSS )`): one port too few and the power wrong, in 43 of
ver_lib's 193 netlists (KM_RG24, KM_COEFF_GEN2, CSADDR24, the KM_MX multiplexers, the GF oscillators,
...). The SPICE netlist was right: it passes each pin's width (`?2`). verilogParse's
`lib/verilog_fixups.yml` patched this afterwards for a hand-kept list of modules (DG_RG_3X1 and DG_BUF6_1X1
were not on it).

- **The fix:** `src/token.c` (print_verilog_primitive) writes `----width(N)` before every pin of N > 1 bits
  (`net_name()` already returns the pin's width); `src/verilog.awk` gives array instance j bits
  (j-1)·N+1 ... j·N of the pin's nets, cyclically, printed as a single instance's bus is printed
  (`{ VDD,VSS}`, or `BUS[a:b]` for consecutive bits).
- **Checked (2026-11-19):** 193 std28_lib schematics (every `sch_path` in verilogParse/ver_lib): 43
  netlists change, and every changed line is an array instance whose wide pin now gets all its bits
  (`{ VDD,VSS}`, `{ VDDA,VSSA}`, `{ VOSC,VSSA}`); nothing else changes. The four patches apply in order
  and come out in the update script's order. `xsup` checks that all 24 DG_RG_3X1 of KM_RG24 get
  `{ VDD,VSS}`.
- **Needs a rebuild** (a C change, not only the awk file): `xsup` builds and installs it.

## Older patch versions (`superseded/`)

When a patch is replaced, its old version moves to `superseded/` (`verilog_nd_names.v1.patch`: version 1
missed the instance lines that `on_single_line()` reads with `getline`, so default instance connections
stayed `.D( D[3:0] )`). `xsup` takes a superseded version out of the clone before applying the current one.
