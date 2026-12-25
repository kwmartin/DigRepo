#!/usr/bin/env bash
# Plot a DSP block's simulated impulse response against CarrySave's Python model.
#
#   tools/plot_filter.sh filter_3e            # after running TST_FILTER_3E in the Main UI
#   tools/plot_filter.sh filter_3e_k8         # after running TST_FILTER_3E_K8
#   tools/plot_filter.sh filter_3e FILE.dat   # another recorder file
#
# NAME is the architecture YAML SimLib/dsp/NAME.yml. The recorder file (default
# ~/.xschem/simulations/OUT_BUS24.dat, where every Main UI iVerilog run writes it) is converted to
# ~/.xschem/simulations/NAME_circuit.txt (tools/bus_to_column.py), compared with CarrySave
# out/NAME_impulse.txt (bit-exact or not), and both frequency responses are plotted with CarrySave
# lib/anal_functs.py: blue = Python model, green = circuit. Press q in the plot to close it.
# Doc: SimLib/docs/DSP_Schematic.md.
set -euo pipefail

VY=/home/Dropbox/programming/Python/lib/venv312/bin/python3
SIMLIB=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
CARRY=/home/Dropbox/programming/Python/CarrySave
SIMDIR=$HOME/.xschem/simulations
TOP=$(dirname "$SIMLIB")
if [[ -f $TOP/verilogparse/lib/glbls.py ]]; then      # a clone of DigRepo: its own folders (as lib/folders.py)
  VY=$TOP/.venv/bin/python
  CARRY=$TOP/carrysave
  SIMDIR=$TOP/work/simulations
fi

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "usage: $0 NAME [RECORDER_FILE]   (NAME: one of: $(cd "$SIMLIB/dsp" && ls *.yml | sed 's/\.yml$//' | tr '\n' ' '))" >&2
  exit 2
fi
NAME=$1
DAT=${2:-$SIMDIR/OUT_BUS24.dat}
ARCH=$SIMLIB/dsp/$NAME.yml
REF=$CARRY/out/${NAME}_impulse.txt
OUT=$SIMDIR/${NAME}_circuit.txt

for f in "$ARCH" "$DAT" "$REF"; do
  [[ -f $f ]] || { echo "missing: $f" >&2; exit 1; }
done
echo "recorder file: $DAT (written $(date -r "$DAT" '+%Y-%m-%d %H:%M'))"

"$VY" "$SIMLIB/tools/bus_to_column.py" "$DAT" --arch "$ARCH" -o "$OUT"
if cmp -s "$OUT" "$REF"; then
  echo "bit-exact: $OUT equals $REF"
else
  echo "DIFFERENT: $OUT and $REF differ (wrong NAME for the last run, or a circuit error)"
fi
"$VY" "$CARRY/lib/anal_functs.py" -l -60 5 "$REF" "$OUT"
