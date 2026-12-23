---
title: "Two-Stage Sine and Cosine Generator: Specifications"
date: "16 December 2026"
documentclass: article
classoption: 10pt
geometry: [letterpaper, top=0.45in, bottom=0.45in, left=0.67in, right=0.67in]
colorlinks: true
header-includes: |
  \usepackage[scaled=0.95]{helvet}
  \renewcommand{\familydefault}{\sfdefault}
  \DeclareUnicodeCharacter{2212}{\ensuremath{-}}
  \usepackage{titling}
  \setlength{\droptitle}{-0.5in}
  \pretitle{\begin{center}\Large\bfseries}
  \posttitle{\end{center}\vspace{-0.16in}}
  \predate{\begin{center}\small}
  \postdate{\end{center}\vspace{-0.16in}}
  \pagestyle{empty}
  \AtBeginDocument{\thispagestyle{empty}}
  \setlength{\parskip}{3pt}
  \renewcommand{\arraystretch}{1.08}
  \setlength{\LTpre}{3pt}\setlength{\LTpost}{3pt}
---
<!-- Regenerate the PDF (from this folder): pandoc sine_cosine_generator_spec.md -o sine_cosine_generator_spec.pdf --pdf-engine=pdflatex
     Sources: docs/records/add_circuit_tst_cordic3_2026-12-16.md; power: out/cordic_timing/generator_spec_a, _b, _c (.yml, .log);
     figure: vy tools/doc_figures.py net_cordic_spectra_short -->

\thispagestyle{empty}\small
The generator produces a sine and a cosine of programmable frequency, one pair of samples per clock. **ACCUM5**, a 36-bit phase
accumulator, sets the frequency; **CORDIC5** converts its 20-bit phase to 21-bit signed cosine (X) and sine (Y) outputs with two 16-word tables and a
two-stage rotation. Output frequency = frequency word × *f*~clk~ / 2^36^ (steps of 0.015 Hz at a 1 GHz clock). 28 nm CMOS, 0.8 V, 53 °C.

| Specification | ACCUM5 | CORDIC5 | Generator |
|:-----------------------------------------------|-------------:|-------------:|-------------:|
| Maximum clock frequency | 4.2 GHz | 2.5 GHz | **2.5 GHz** |
| Power at a 1 GHz clock ^(1)^ | 0.64 mW | 9.64 mW | **10.3 mW** |
| Power at a 2.5 GHz clock ^(1)^ | 1.4 mW | 20.6 mW | **22.0 mW** |
| Latency, clock periods ^(2)^ | 1 | 5 | **6** |
| Total number of gates ^(3)^ | 325 | 4,282 | **4,607** |
| \hspace{1em}of which flip-flops | 37 | 215 | 252 |
| Largest spur | | | **−120.4 dBc** |
| Signal-to-noise ratio, 0 to *f*~clk~ | | | **114.2 dB** |
| Average noise density at a 1 GHz clock ^(4)^ | | | **−204 dBc/Hz** |

![](../figures/net_cordic_spectra_short.pdf){width=100%}

\footnotesize
**Figure:** spectrum of the digital output X + jY at three output frequencies; 65,536 samples, one bin = *f*~clk~/65,536, levels relative to
the output tone (dBc). The largest spur is set by the 20-bit phase (6.02 dB per bit).

^(1)^ At output frequency (b), the highest of the three shown; the total is 9.7, 10.3 and 10.1 mW at 1 GHz for (a), (b) and (c). 2.5 GHz is scaled
from the 1 GHz result: leakage (2.5 mW) constant, the rest proportional to the clock.\
^(2)^ ACCUM5: from the frequency word to the phase; a carry from the lower
16 bits takes one clock more.\
^(3)^ Standard cells of all kinds, buffers and flip-flops included.\
^(4)^ All unwanted power, spurs included, spread evenly over *f*~clk~:
−114.2 − 10 log~10~(10^9^).

**Basis:** simulation of the gate-level netlist before layout, with estimated wiring. Maximum clock frequency is from static timing analysis
between registers. Glitch power is not included, and the circuit has not yet been simulated at transistor level.
