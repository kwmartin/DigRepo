# Record: change list for the signed complex multiplier (2026-11-27)

Completed work list, moved unchanged from the former docs/records/change_list_2026-11-27.md (2026-12-04).

## 5. Change list: signed complex multiplier (2026-11-27)

This section is the work list, dated 2026-11-27, for replacing the quadrant-rotation complex multiplier
KM_CMPLX_MULT3 with a design that takes signed inputs and coefficients directly. It records the decisions D1–D4
(5.1), the new cells and where each is swapped in (5.2), and the steps every new cell needs (5.3). It also gives
the assessment behind D3 and D4 (5.4) and what was deliberately left out (5.5).

Replaces the quadrant-rotation design KM_CMPLX_MULT3. The exact target is
`arch/km_complex_mult_signed.yml`. Existing cells read for this list (pins and instances; internal
connections not traced): KM_CMPLX_MULT3, KM_COEFF_GEN4, KM_CS_MULT1 (Verilog), KM_COEFF_MUX2, CSA20_A3,
CSA24_A3.

### 5.1 Decisions

The four decisions that shaped the signed complex multiplier: coefficient scaling (D1), where the registers go
(D2), how the schematics are drawn (D3), and how the test reference is made (D4). Each gives the decision, its
date and who made it, and the check that supports it.

- **D1, coefficient scaling: decided 2026-11-27, fix (a).** c, d (and C of the single multiplier) are
  Q1.19: 2^19 = 1.0, kept within ±(2^19 − 1) by the coefficient software, so ±1.0 is ±(1 − 2^-19).
  The 20-bit outputs are Y = O[22:3] (was O[23:4]), so 1 Y LSB = 8 O LSB. O[23] is now a guard bit:
  O[23] ≠ O[22] flags that Y has overflowed (|Y| ≥ 2^19, e.g. |a + jb| > 2^19 rotated by a unit
  coefficient). The old design (21-bit RCOEF, QCOEF after rotation into quadrant 0, 2^20 = 1.0) had one
  coefficient bit more. Checked: `tools/km_signed_arch.py`, 200,042 (C, SIG) pairs, Y = ⌊C·SIG/2^19⌋ −
  (0…1); `tools/km_complex_arch.py`, 20,625 cases, YRE error −1.167…+0.317, YIM −1.713…0 Y LSB where not
  flagged; 738 (real) and 752 (imaginary) cases flagged, all with the exact value outside (or within
  1.5 Y LSB of the edge of) the 20-bit range. The flag itself (one XOR per output) is not yet in the
  netlist.
- **D2, registers.** KM_CMPLX_MULT3 stays unchanged; KM_CMPLX_MULT4 is the new design (the
  rule of section 1). KM_COEFF_GEN2 (inside KM_COEFF_GEN4) holds the table in 15 enabled registers
  KM_RGE24, loaded on UPD, with INIT and CLK: KM_COEFF_GEN5 keeps them, because they make the table bus
  static (the reason it is off the timing path). KM_CMPLX_MULT3's INIT, CLK and QD serve the quadrant
  logic, which KM_CMPLX_MULT4 does not have: KM_CMPLX_MULT4 is combinational (no INIT, CLK, QDK, QD),
  and registers stay in the parents (approved by the designer, 2026-11-27).
- **D3, how to draw.** Designer, 2026-11-27: extend the DSP filter YAML format and `dsp_schematic.py`
  (assessment in 5.4); to be implemented, plan `~/.claude/plans/signed-cmplx-schematic-gen.md`.
- **D4, test reference.** Designer, 2026-11-27: yes, as part of the extended `--testbench` (5.4);
  same plan.

### 5.2 New cells (STD/km_lib)

The table lists each new library cell, the existing cell it is based on (which stays unchanged, by the rule of
section 1), what it is, and the parent cells it is swapped into. The cells reused unchanged, and what about them
is still to be checked, follow the table.

| New cell | Based on (unchanged) | What it is | Swapped into |
|---|---|---|---|
| CSA16_A3 | CSA20_A3 | 16-bit carry-save row, CRY[16] = carry out kept | KM_CS_MULT3 |
| KM_COEFF_MUX3 | KM_COEFF_MUX2 | outputs V0 8 b, V1 12 b, V2 16 b, V3 20 b (16:1), V4 24 b (8:1, D0…D7) instead of five zero-filled 24-bit ones | KM_CS_MULT3 |
| KM_CS_MULT3 | KM_CS_MULT2, KM_CS_MULT1 | KM_COEFF_MUX3 → CSA16_A3 → CSA20_A3 → CSA24_A3 → CSA24_A2S1E (−8C when SIG[19]); output the pair (S, C); no INV input | KM_CMPLX_MULT4, KM_COEFF_MULT5 |
| KM_COEFF_GEN5 | KM_COEFF_GEN4 | two tables k·c, k·d (k = 0…15), 24-bit two's complement from signed c, d sign-extended; 7 CLA24 + 1 INV24 per table; no KM_TRNSFRM1, no QDK | parents of KM_COEFF_GEN4 (new numbers): CMPLX_FLTR3C, TST_CMPLX_MLTPLY, TST_CMPLX_FLTR3A |
| KM_CMPLX_MULT4 | KM_CMPLX_MULT3 | 4 KM_CS_MULT3; real: 2 CSA24_A2S1 + CLA24; imaginary: 2 CSA24_A3 + CLA24; no KM_QD_GNRT, KM_TRNSF2NOREG, KM_SWAPNOREG | parents of KM_CMPLX_MULT3 (new numbers): CMPLX_REG1, TST_CMPLX_MLTPLY |
| KM_COEFF_MULT5 | KM_COEFF_MULT4 | single signed product: KM_CS_MULT3 + CLA24 | TST_COEFF_MLTPLY (new number) |

Reused unchanged: CSA20_A3, CSA24_A3, CSA24_A2S1, CSA24_A2S1E, CLA24. To check first: CSA20_A3 and
CSA24_A3 have SUM one bit wider than their inputs (SUM[20:0], SUM[24:0]); what that bit is, and that
CRY[20] / CRY[24] are true carries out, is not yet read.

### 5.3 For each new cell

Every new cell of 5.2 goes through these four steps before it is used: its Verilog module, its pin order, a
bit-exact test bench, and buffering so that no node's load ratio exceeds 4.

1. Verilog module in `ver_lib` (stage 7).
2. Pin order entry in `STD/km_lib/pin/pinOrder.yml`.
3. Test bench `TST_<CELL>` in `km_tb_lib`, bit-exact against the netlist YAML (stage 8; needs D4).
4. Buffers to load ratio ≤ 4 (global rule: load capacitance / input capacitance of the driving
   inverter). Largest fan-outs from `tools/km_complex_arch.py`: AC_M0[7] (sign bit of mux M0 in product
   AC) 9 inputs; c[19], d[19] 179 inputs each (static coefficient bus, off the timing path but must
   settle after a coefficient write). Mux select decoders are not in the netlist yet.

### 5.4 Assessment of D3 (drawing) and D4 (test reference), 2026-11-27

This assessment, written before D3 and D4 were decided, compares what the DSP format and `dsp_schematic.py`
could do with what the new cells needed. It lists the extensions needed for drawing (D3) and for the test
reference (D4), with a size estimate for each. Both were later met by the structural cell files (3.3) and
`tools/arch_bench.py` (3.7).

**What the DSP format and `SIMLIB/tools/dsp_schematic.py` (466 lines) do today:** one datapath width
(`block.width`, 24); operations `coef` (shift: a sign-extended slice, wired as a label such as
`R3B,R3B,R3[23:2]`, R3B being the buffered sign bit), `csa` (CSA24_A3 or CSA24_A2S1, chosen by the
`plus`/`minus` lists), `cpa` (CLA24) and registers (KM_REGS24); placement in one row per register group;
`--testbench` writes TST_<NAME> with an OUT_BUS24 recorder and its VerilogSpecs YAML.

**D3, what the new cells need beyond that:**

1. A width per operation (CSA16_A3, CSA20_A3, 8/12/16/20/24-bit mux outputs).
2. Inputs with sign copies at any position (`{8{M0[7]}, M0}`): a generalization of the existing
   sign-buffer label.
3. New operations: `mux` (select by SIG bits from the table bus), `inv`, `wire` (table shifts), `csa`
   with an enable pin (CSA24_A2S1E, ENBL = SIG[19]), and `inst` (a sub-block, e.g. KM_CS_MULT3 inside
   KM_CMPLX_MULT4).
4. Two-dimensional bus ports (`D[15:0][23:0]`, as KM_COEFF_MUX2 already uses).
5. A placement rule for blocks without registers (by adder level, one column per level) in place of
   rows per register group.
6. `dsp_sim.py` simulating the same additions, or the checker `tools/km_signed_arch.py` reading the
   extended format, so that one YAML drives simulation, drawing and test vectors.

Leaf cells need no generator: CSA20_A3 is drawn as one bus-array instance each of EXOR_3X1 and
AB_AC_BC, a BUF4_1X1 (probably SUM[20], the sign copy) and a TI_LO (CRY[0]), so CSA16_A3 is a copy
with the bus widths changed. The narrow mux cells (16:1 at 8, 12, 16 and 20 bits, from KM_MX_16X24)
probably likewise; KM_MX_16X24's structure is not read yet.

Verdict: extending the format is possible; items 1–4 extend what exists, item 5 is new layout code.
Estimate (not measured): a few hundred lines in `dsp_schematic.py`, and the netlists of 3.3 rewritten in
the extended format.

**D4, what the test-reference script needs:** pick vectors (corners and random); write the bench's
VerilogSpecs YAML (`TimeSpcs`: one entry per clock period with the inputs in hex; for KM_COEFF_GEN5
first a coefficient load with UPD); one OUT_BUS24 recorder per 24-bit output, each with its own
`FILENAME` (all default to `OUT_BUS24.dat`), recording O rather than Y so every bit is checked; write the
expected values from the netlist simulator in the format `SIMLIB/tools/bus_to_column.py` produces, so
the comparison is `cmp`, as for the filters. Every piece except the vector writer exists. Open points:
the bench generator handles one input and one recorder today (TST_FILTER_3E); the sampling time for a
combinational cell (inputs after one falling edge, sample at the next; PER = 2500 in TST_FILTER_3E)
must exceed the cell's delay. Estimate: about 150 lines, best written as part of the extended
`--testbench`.

### 5.5 Not in this list

Items seen while writing the change list but deliberately left out of it, each with the reason.

- The deferred KM_COEFF_MULT4 improvements of `docs/designs/lut_multiplier.md` section 8.2 (not started,
  by the designer's choice).
- Possible typos in the Swift `CmplxMlt.mult2` (`cmplx_mult.swift`: `sqr[3]` reads `crq[2]`, `sqr[4]`
  writes `crq[4]`, the qr and qq chains use `rneg`); seen by reading, not run. Only matters if the Swift
  model is used as a reference.
