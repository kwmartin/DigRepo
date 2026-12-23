# Carry-save block names: inventory and proposal (2026-11-26)

Read-only inventory of the carry-save cells in `~/.xschem/verilogParse/lib/std28_lib`. Nothing
has been renamed. Each function was derived from the cell's transistors: xschem batch netlist,
leaf logic from the devices, then 3000 random vectors. "Value" is `SUM + CRY` mod 2^(n+1),
with the inputs signed; the 8-bit slices count CRY with weight 2. Scripts and netlists:
`/tmp/claude-1000/-home-Dropbox-programming-Python-CarrySave/fdc4e496-51c4-41a6-9ab2-875848edfbb7/scratchpad/inv1/`.

## 1. The cells

| cell | function (from the devices) | used in (std28_lib schematics) |
|---|---|---|
| CSADDR20 | A + B + C | CX_CSADD |
| CSADDR20M | A + B − C | CX_CSA2M, CX_CSA2MB, CX_CSA2MC |
| CSADDR24 | A + B + C | 12 (KM_COEFF_MULT*, KM_COEFF_GEN*, KM_CMPLX_MULT*, COEFF_GEN3, ...) |
| CSADDR24M | A + B − C | COEFF_GEN3, KM_COEFF_GEN, KM_COEFF_GEN2, TST_CSADDR24 |
| CSADDR24P | **bug**: label `B23,B[23:0]` (g17 at 1190,500) makes an undriven net `B23`. With `B[23],B[23:0]`: A + B + ENBL·C | none |
| CSADDR24P2 | **bug**: the same label. With `B[23],B[23:0]`: A + B + ENBL·(C + 1) | KM_COEFF_MULT, KM_COEFF_MULT2 |
| CSADDR24P3 | A + B + C + ENBL | KM_COEFF_MULT |
| CSADDR24P4 | ENBL=0: A + B; ENBL=1: −(A + B + C[7:0]) − 2 (negates; only C[7:0] counts). For signed multiplication by inversion (designer) | KM_COEFF_MULT2, KM_CS_MULT1 |
| CSADDR24P5 | A + B + 2·ENBL (no C input) | KM_COEFF_MULT2, KM_CS_MULT1 |
| CSADDR24P6 | A + B − ENBL·C | KM_CS_MULT2 |
| CSSLCA (8-bit slice) | ENBL=0: A + B; ENBL=1: ~(A + B + C) (outputs inverted) | CSADDR24P4 |
| CSSLCB (8-bit slice) | ENBL=0: A + B; ENBL=1: ~(A + B); C is not used | CSADDR24P4 |
| CSSLCC (8-bit slice) | not a sum per slice | none |
| CSSLCD (8-bit slice) | A + B − 1 − ENBL·C (inputs ~(ENBL·C)) | CSADDR24P6 (used by KM_CS_MULT2, in KM_COEFF_MULT4) |
| CSMX_3X1 | a mux, not an adder | CSSLCA, CSSLCB |
| CX_CSADD, CX_CSA2M, CX_CSA2MC | complex (R, Q) rows: 2 CSADDR20(M) + 2 CLA20; function not yet derived | CMPLX_FLTR3B, TST_CMPLX_FLTR3A |
| CX_CSA2MB | the same, 4 CSADDR20M | none |
| KM_CS_MULT1, KM_CS_MULT2 | coefficient multipliers built from the rows above | KM_CMPLX_MULT1..3, KM_COEFF_MULT3 / KM_COEFF_MULT4 |
| FADDR_3X2, HADDRA, HADDRB, HADDRC, KM_HADDRC, ... | full and half adder leaf cells | FADDR_3X2 22 schematics, HADDRA 18, ... |

KM_CSA1 and KM_CSB1/2/4 are current-source cells, not carry-save blocks, and are left out.

## 2. Where the names are used (files)

| name | std28_lib | ~/IC_Design/Testbenches | ~/.xschem/simulations | ~/.xschem other | ~/IC_Design/Viewdraw (legacy) | /home/Dropbox/programming |
|---|---|---|---|---|---|---|
| CSADDR24 | 19 | 46 | 37 | 40 | 115 | CarrySave doc, Swift/TwosCmplt CircuitLib |
| CSADDR24M | 10 | 41 | 25 | 19 | 53 | Swift CircuitLib |
| CSADDR24P4 / P5 | 10 / 9 | 40 / 39 | 24 / 22 | 15 / 15 | 48 / 49 | Swift CircuitLib |
| CSADDR24P6, CSSLCD | 5 | 8 | 10 | 17 | 1–2 | CarrySave (doc, km_coeff_mult4.py), Swift CircuitLib |
| CSADDR20, 20M, P, P2, P3, CX_* | 6–9 | 1–6 | 0–3 | 1–3 | 24–48 | — |
| FADDR_3X2 | 56 | 550 | 125 | 298 | 464 | 458 mentions (old logsim copies included) |
| HADDRA | 45 | 429 | 34 | 191 | 299 | 387 mentions |

The full and half adders are named in thousands of files, in gate_table.yml, in the Verilog
library and in SimLib. The carry-save rows are named in tens of files.

## 3. Proposed scheme

`CSA<w>[S]_<terms>`, named for what `SUM + CRY` equals, as the TwosCmpltLib primitives are
(`csA3`, `csA2S1`, `csA3p1`, ...):

- `w`: the input width in bits. The outputs are w + 1 bits.
- `S` after the width: a slice whose CRY is not shifted (bit i of CRY has weight 2^(i+1)).
- `A<k>` adds k inputs; `S<k>` subtracts k inputs.
- `P<k>` / `M<k>` adds / subtracts the constant k. Upper case, because SPICE ignores case.
- A trailing `E` on a term: that term counts only when ENBL = 1.

| now | proposed | function |
|---|---|---|
| CSADDR20 | CSA20_A3 | A + B + C |
| CSADDR20M | CSA20_A2S1 | A + B − C |
| CSADDR24 | CSA24_A3 | A + B + C |
| CSADDR24M | CSA24_A2S1 | A + B − C |
| CSADDR24P3 | CSA24_A3P1E | A + B + C + ENBL |
| CSADDR24P5 | CSA24_A2P2E | A + B + 2·ENBL |
| CSADDR24P6 | CSA24_A2S1E | A + B − ENBL·C |
| CSSLCD | CSA8S_A2S1EM1 | A + B − ENBL·C − 1 (slice) |
| CSADDR24P2 (after the fix) | CSA24_A2A1EP1E | A + B + ENBL·(C + 1) |
| CSADDR24P4 | CSA24_A2_NEGE | ENBL=0: A + B; ENBL=1: −(A + B + C[7:0]) − 2 |
| CSSLCA | CSA8S_A3_NEGE | slice of CSA24_A2_NEGE, with C |
| CSSLCB | CSA8S_A2_NEGE | slice of CSA24_A2_NEGE, without C |

Not renamed until the designer decides:

- `NEGE` (a new term): the result is negated when ENBL = 1. CSADDR24P4 was for signed
  multiplication by inverting the inputs and outputs (designer, 2026-11-26).
- **CSADDR24P and CSADDR24P2:** label fixed 2026-11-26 (`B23,B[23:0]` → `B[23],B[23:0]` on g17;
  std28_lib, not yet committed). Netlisted again: the functions above, exactly.
- **Decisions (designer, 2026-11-26):** the scheme is accepted; P4/CSSLCA/CSSLCB may be renamed
  (no longer needed); Swift/TwosCmplt `Resources/CircuitLib` is generated by its pipeline:
  backed up to `~/backups/CircuitLib_2026-11-26/`, then not edited by hand.
- **Next:** plan the rename (phase 1 of the global two-phase planning rule), in a fresh session.
- **Unused:** CSADDR24P, CSSLCC and CX_CSA2MB. Move them to `archive/` rather than rename them.
- **CX_*:** name them after their functions are derived, e.g. `CX_CSA20_A3`.
- **KM_CS_MULT1/2 and CSMX_3X1:** not carry-save rows; keep their names.
- **Full and half adders:** keep their names. The many references make a rename costly, and it
  gains nothing for the carry-save work. FADDR and FADDR_3X2B are unused and could be archived.

Every rename must also update:

- the std28_lib `.sch`/`.sym` files: file names, `MODEL=`, `schematic=`, `C {...}`;
- the testbenches in `~/IC_Design/Testbenches`;
- Swift/TwosCmplt `Resources/CircuitLib`: file names and `module_index.yml` (are these
  generated from the netlists?);
- the CarrySave docs and `km_coeff_mult4.py`.

The saved netlists in `~/.xschem/simulations` are regenerated, not edited. The Viewdraw legacy
files are left alone.
