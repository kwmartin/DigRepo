#!/bin/sh
# Update xschem from GitHub and keep our local patches (designer, 2026-11-15).
#
#   /home/martin/.xschem/verilogParse/xschem_patches/update_xschem.sh [--no-pull] [--no-install]
#   (alias: xsup)
#
# Run it from any directory, on g22 and on g23, instead of a plain `git pull` in the xschem clone.
#  1. takes every *.patch of this folder out of the clone (git apply --reverse), so `git pull`
#     never meets a local change;
#  2. git pull --ff-only (skipped with --no-pull);
#  3. puts each patch back. A patch that upstream has already taken is reported and skipped; one
#     that no longer applies stops the script with the files left as pulled (nothing half-applied);
#  4. builds as in the clone's README_KM (./configure --debug --prefix=/usr/local, make) and installs
#     with umask 022 (the designer's umask 027 would make the installed files root-only), then makes
#     everything installed readable as root: folders 755, files 644, executable bits kept
#     (chmod -R u=rwX,go=rX), the binary 755. Skipped with --no-install;
#  5. checks: every installed file is readable, the installed awk files are the patched ones, a
#     batch Verilog netlist of TST_MX_16X16C has 16 distinct D15_..D0_ ports, and the upstream
#     reproducer upstream/two_d_top.sch netlists with D1_/D0_ ports and connections
#     (verilog_nd_names.patch); upstream/slice_top.sch and KM_CS_MULT1 declare the bits outside a
#     pin's range as S_4 / S_24, C_24, not as a second S (verilog_port_slice.patch).
#     get_number() reads SPICE numbers as SPICE does: 1M = 1e-3, 5mA = 5e-3 (verilog_spice_numbers.patch).
#     All 24 DG_RG_3X1 of KM_RG24's RG[23:0] get { VDD,VSS} (verilog_wide_array_pins.patch).
# Overrides (for testing without root): XSCHEM_SRC (the clone, default
# /home/martin/IC_Design/Xschem/xschem), XSCHEM_PREFIX (default /usr/local), SUDO (default sudo).
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
XS=${XSCHEM_SRC:-/home/martin/IC_Design/Xschem/xschem}
PREFIX=${XSCHEM_PREFIX:-/usr/local}
SUDO=${SUDO-sudo}
SHARE=$PREFIX/share/xschem
TEST_SCH=/home/martin/.xschem/std28_lib/km_tb_lib/sch/TST_MX_16X16C.sch
PULL=1
INSTALL=1
for a in "$@"; do
  case $a in
    --no-pull) PULL=0 ;;
    --no-install) INSTALL=0 ;;
    *) echo "unknown option $a (use --no-pull, --no-install)"; exit 2 ;;
  esac
done

cd "$XS"
echo "xschem clone: $XS ($(git log -1 --format='%h %ci'))"

# 1. take our patches out: only a patch applied as a local change (in the working tree, not in
#    the committed HEAD, which may already hold it once upstream has taken it)
#    Older versions of a patch, kept in superseded/, are taken out the same way, so a machine that
#    still carries one moves to the current version.
TAKEN=""
for p in "$HERE"/*.patch "$HERE"/superseded/*.patch; do
  [ -f "$p" ] || continue
  if git apply --reverse --check "$p" 2>/dev/null && \
     ! git apply --cached --reverse --check "$p" 2>/dev/null; then
    git apply --reverse "$p"
    TAKEN="$TAKEN $p"
    echo "taken out:   $(basename "$p")"
  fi
done
if ! git diff --quiet; then
  echo "STOP: the clone has other changes to tracked files (not from $HERE):"
  git status --short --untracked-files=no
  for p in $TAKEN; do git apply "$p"; done   # leave the clone as it was
  exit 1
fi

# 2. pull
if [ $PULL -eq 1 ]; then
  git pull --ff-only
fi

# 3. put the patches back
for p in "$HERE"/*.patch; do
  if git apply --reverse --check "$p" 2>/dev/null; then
    echo "upstream already has $(basename "$p"): not applied (it can be moved out of $HERE)"
  elif git apply --check "$p" 2>/dev/null; then
    git apply "$p"
    echo "applied:     $(basename "$p")"
  else
    echo "STOP: $(basename "$p") no longer applies to the pulled xschem. Nothing is applied or built."
    echo "      See what upstream changed:  git -C $XS log -p -3 -- src/"
    for q in "$HERE"/*.patch; do
      if [ "$q" != "$p" ] && git apply --reverse --check "$q" 2>/dev/null; then git apply --reverse "$q"; fi
    done
    exit 1
  fi
done

if [ $INSTALL -eq 0 ]; then
  echo "done (not built or installed: --no-install)"
  exit 0
fi

# 4. build (README_KM) and install with umask 022
./configure --debug --prefix="$PREFIX"
make
$SUDO sh -c 'umask 022; make install' 2>&1 | tee make.log
$SUDO chmod -R u=rwX,go=rX "$SHARE" "$PREFIX/share/doc/xschem"
$SUDO chmod 755 "$PREFIX/bin/xschem"
if [ -f "$PREFIX/share/man/man1/xschem.1" ]; then $SUDO chmod 644 "$PREFIX/share/man/man1/xschem.1"; fi

# 5. checks
BAD=$(find "$SHARE" "$PREFIX/share/doc/xschem" \( -type d ! -executable -o ! -readable \) -print 2>&1 | head -5)
if [ -n "$BAD" ]; then echo "STOP: installed files you cannot read:"; echo "$BAD"; exit 1; fi
echo "check:       every installed file is readable"
for p in "$HERE"/*.patch; do
  for f in $(sed -n 's|^+++ b/src/\([^[:space:]]*\).*|\1|p' "$p"); do
    if [ -f "$SHARE/$f" ]; then
      if cmp -s "src/$f" "$SHARE/$f"; then echo "check:       $SHARE/$f = patched src/$f"
      else echo "STOP: $SHARE/$f differs from src/$f"; exit 1; fi
    fi
  done
done
if [ -f "$TEST_SCH" ]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/xsup.XXXXXX")
  (cd "$T" && timeout 120 "$PREFIX/bin/xschem" -x -q --command \
     "set netlist_dir {$T}; set XSCHEM_SHAREDIR {$SHARE}; xschem set netlist_type verilog; xschem netlist; xschem exit closewindow force" \
     "$TEST_SCH" >/dev/null 2>&1) || true
  V="$T/TST_MX_16X16C.v"
  N=0; DUP=1
  if [ -f "$V" ]; then
    N=$(sed -n '/^module TST_MX_16X16C/,/^);/p' "$V" | grep -c 'input wire \[15:0\] D[0-9]*_,\{0,1\}$' || true)
    DUP=$(sed -n '/^module TST_MX_16X16C/,/^);/p' "$V" | grep -o 'wire[^,]*' | awk '{print $NF}' | sort | uniq -d | wc -l)
  fi
  rm -f "$T"/*.v "$T"/.TST_MX_16X16C_* 2>/dev/null || true
  rmdir "$T" 2>/dev/null || true
  if [ "$N" -eq 16 ] && [ "$DUP" -eq 0 ]; then
    echo "check:       TST_MX_16X16C netlists with 16 distinct ports D15_..D0_"
  else
    echo "STOP: TST_MX_16X16C's Verilog netlist has $N D<k>_ ports and $DUP repeated port names"
    echo "      (expected 16 and 0): the 2-D name patch is not working in the installed xschem."
    exit 1
  fi
else
  echo "check skipped: $TEST_SCH not found"
fi
# the reproducer sent upstream (upstream/two_d_top.sch: xschem's own devices only, default instance
# connections), netlisted with xschem's own xschemrc as on a plain install
UP=$HERE/upstream
if [ -f "$UP/two_d_top.sch" ]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/xsup.XXXXXX")
  printf 'source %s/xschemrc\nappend XSCHEM_LIBRARY_PATH :%s\n' "$SHARE" "$UP" > "$T/rc"
  (cd "$T" && timeout 120 "$PREFIX/bin/xschem" -x -q --rcfile "$T/rc" --command \
     "set netlist_dir {$T}; set XSCHEM_SHAREDIR {$SHARE}; xschem set netlist_type verilog; xschem netlist; xschem exit closewindow force" \
     "$UP/two_d_top.sch" >/dev/null 2>&1) || true
  OK=0
  if [ -f "$T/two_d_top.v" ] && grep -q 'input wire \[3:0\] D1_,' "$T/two_d_top.v" && \
     grep -q '\.D1_( D1_\[3:0\] )' "$T/two_d_top.v" && grep -q '\.D0_( D0_\[3:0\] )' "$T/two_d_top.v"; then OK=1; fi
  rm -f "$T"/two_d_top.v "$T"/.two_d_top_* "$T/rc" 2>/dev/null || true
  rmdir "$T" 2>/dev/null || true
  if [ $OK -eq 1 ]; then
    echo "check:       upstream/two_d_top.sch: ports D1_, D0_ and X1's .D1_(...) .D0_(...)"
  else
    echo "STOP: upstream/two_d_top.sch does not netlist with D1_/D0_ ports and connections:"
    echo "      the 2-D name patch is not working for default instance connections."
    exit 1
  fi
fi
# range-first and index-first 2-D buses together (version 3, 2026-11-18): KM_COEFF_MUX1 has the
# range-first port D[15:0][23:0] (kept packed, upstream 5ed6228b) and places KM_MX_16X24, whose
# 16 pins D[15][23:0] ... D[0][23:0] are index first (folded to D15_ ... D0_)
MIX=/home/martin/.xschem/std28_lib/km_lib/sch/KM_COEFF_MUX1.sch
if [ -f "$MIX" ]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/xsup.XXXXXX")
  (cd "$T" && timeout 300 "$PREFIX/bin/xschem" -x -q --command \
     "set netlist_dir {$T}; set XSCHEM_SHAREDIR {$SHARE}; xschem set netlist_type verilog; xschem netlist; xschem exit closewindow force" \
     "$MIX" >/dev/null 2>&1) || true
  V="$T/KM_COEFF_MUX1.v"
  PACKED=0; ROWS=0
  if [ -f "$V" ]; then
    PACKED=$(sed -n '/^module KM_COEFF_MUX1/,/^);/p' "$V" | grep -c 'input wire \[15:0\]\[23:0\] D,' || true)
    ROWS=$(sed -n '/^module KM_MX_16X24/,/^);/p' "$V" | grep -o 'wire \[23:0\] D[0-9]*_' | sort -u | wc -l)
  fi
  rm -f "$T"/*.v "$T"/.KM_COEFF_MUX1_* 2>/dev/null || true
  rmdir "$T" 2>/dev/null || true
  if [ "$PACKED" -eq 1 ] && [ "$ROWS" -eq 16 ]; then
    echo "check:       KM_COEFF_MUX1: port [15:0][23:0] D kept packed; KM_MX_16X24: 16 ports D15_..D0_"
  else
    echo "STOP: KM_COEFF_MUX1's netlist: packed D port $PACKED (expected 1), KM_MX_16X24 D<k>_ ports $ROWS"
    echo "      (expected 16): range-first and index-first 2-D buses are not both handled."
    exit 1
  fi
else
  echo "check skipped: $MIX not found"
fi
# a pin that is a slice of a wider net (verilog_port_slice.patch, 2026-11-18): the bit outside the
# pin's range gets its own name instead of a second declaration of the port's name.
#  - upstream/slice_top.sch (the reproducer sent upstream): slice_cell's pin S[3:0] on the net S[4:0]
#  - KM_CS_MULT1: pins S[23:0], C[23:0] on CSA5's S[24:0], C[24:0]
if [ -f "$UP/slice_top.sch" ]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/xsup.XXXXXX")
  printf 'source %s/xschemrc\nappend XSCHEM_LIBRARY_PATH :%s\n' "$SHARE" "$UP" > "$T/rc"
  (cd "$T" && timeout 120 "$PREFIX/bin/xschem" -x -q --rcfile "$T/rc" --command \
     "set netlist_dir {$T}; set XSCHEM_SHAREDIR {$SHARE}; xschem set netlist_type verilog; xschem netlist; xschem exit closewindow force" \
     "$UP/slice_top.sch" >/dev/null 2>&1) || true
  OK=0
  if [ -f "$T/slice_top.v" ] && grep -q '^wire S_4 ;' "$T/slice_top.v" && ! grep -q 'wire \[4:4\] S ;' "$T/slice_top.v"; then OK=1; fi
  rm -f "$T"/slice_top.v "$T"/.slice_top_* "$T/rc" 2>/dev/null || true
  rmdir "$T" 2>/dev/null || true
  if [ $OK -eq 1 ]; then
    echo "check:       upstream/slice_top.sch: bit S[4] outside pin S[3:0] declared as wire S_4"
  else
    echo "STOP: upstream/slice_top.sch: no 'wire S_4' (or S declared twice): the port-slice patch is"
    echo "      not working in the installed xschem."
    exit 1
  fi
fi
MULT=/home/martin/.xschem/std28_lib/km_lib/sch/KM_CS_MULT1.sch
if [ -f "$MULT" ]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/xsup.XXXXXX")
  (cd "$T" && timeout 300 "$PREFIX/bin/xschem" -x -q --command \
     "set netlist_dir {$T}; set XSCHEM_SHAREDIR {$SHARE}; xschem set netlist_type verilog; xschem netlist; xschem exit closewindow force" \
     "$MULT" >/dev/null 2>&1) || true
  V="$T/KM_CS_MULT1.v"
  NEW=0; DUP=0
  if [ -f "$V" ]; then
    NEW=$(sed -n '/^module KM_CS_MULT1/,/^endmodule/p' "$V" | grep -c '^wire [SC]_24 ;' || true)
    DUP=$(sed -n '/^module KM_CS_MULT1/,/^endmodule/p' "$V" | grep -c '^wire \[24:24\] [SC] ;' || true)
  fi
  rm -f "$T"/*.v "$T"/.KM_CS_MULT1_* 2>/dev/null || true
  rmdir "$T" 2>/dev/null || true
  if [ "$NEW" -eq 2 ] && [ "$DUP" -eq 0 ]; then
    echo "check:       KM_CS_MULT1: bits 24 of S and C declared as S_24, C_24"
  else
    echo "STOP: KM_CS_MULT1's netlist: $NEW of S_24/C_24 (expected 2), $DUP second declarations of S/C"
    echo "      (expected 0): the port-slice patch is not working in the installed xschem."
    exit 1
  fi
else
  echo "check skipped: $MULT not found"
fi
# SPICE numbers in instance parameters (verilog_spice_numbers.patch, 2026-11-18): the installed
# verilog.awk's get_number() must read 1M as milli (1e-3), 1MEG as mega and 5mA as 5e-3
FN=$(mktemp "${TMPDIR:-/tmp}/xsup.XXXXXX")
awk '/^function get_number/,/^}/' "$SHARE/verilog.awk" > "$FN"
GOT=$(for v in 1M 1MEG 5mA 2.2K; do awk -v X=$v -f "$FN" -e 'BEGIN{printf "%s ", get_number(X)}'; done)
rm -f "$FN"
if [ "$GOT" = "0.001 1000000 0.005 2200 " ]; then
  echo "check:       SPICE numbers: 1M -> 0.001, 1MEG -> 1000000, 5mA -> 0.005, 2.2K -> 2200"
else
  echo "STOP: the installed verilog.awk reads 1M 1MEG 5mA 2.2K as: $GOT"
  echo "      (expected 0.001 1000000 0.005 2200): the SPICE-number patch is not working."
  exit 1
fi
# a wide pin on an instance array (verilog_wide_array_pins.patch, 2026-11-19): every DG_RG_3X1 of
# KM_RG24's RG[23:0] gets both power nets, not VDD and VSS in turn
RG=/home/martin/.xschem/std28_lib/km_lib/sch/KM_RG24.sch
if [ -f "$RG" ]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/xsup.XXXXXX")
  (cd "$T" && timeout 120 "$PREFIX/bin/xschem" -x -q --command \
     "set netlist_dir {$T}; set XSCHEM_SHAREDIR {$SHARE}; xschem set netlist_type verilog; xschem netlist; xschem exit closewindow force" \
     "$RG" >/dev/null 2>&1) || true
  BOTH=0; ONE=0
  if [ -f "$T/KM_RG24.v" ]; then
    BOTH=$(grep -c 'DG_RG_3X1 .*{ *VDD,VSS *} *);' "$T/KM_RG24.v" || true)
    ONE=$(grep -cE 'DG_RG_3X1 .*,  (VDD|VSS)  \);' "$T/KM_RG24.v" || true)
  fi
  rm -f "$T"/*.v "$T"/.KM_RG24_* 2>/dev/null || true
  rmdir "$T" 2>/dev/null || true
  if [ "$BOTH" -eq 24 ] && [ "$ONE" -eq 0 ]; then
    echo "check:       KM_RG24: all 24 DG_RG_3X1 of RG[23:0] get { VDD,VSS}"
  else
    echo "STOP: KM_RG24's netlist: $BOTH of 24 DG_RG_3X1 get { VDD,VSS}, $ONE get one power net"
    echo "      (expected 24 and 0): the wide-array-pin patch is not working in the installed xschem."
    exit 1
  fi
else
  echo "check skipped: $RG not found"
fi
echo "done. next: re-netlist your Verilog test benches in xschem"
