v {xschem version=3.4.8RC file_version=1.3
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
* CMPLX_REG2A: CMPLX_REG1 edited by hand-style script (plan signed-cmplx-schematic-gen step 9, method A)
}
G {}
K {}
V {}
S {}
F {}
E {}
N 160 210 180 210 {lab=RC[15:0][23:0]}
N 160 180 180 180 {lab=XR[19:0]}
N 140 420 160 420 {lab=XQO[19:0]}
N 160 300 180 300 {lab=QC[15:0][23:0]}
N 160 270 180 270 {lab=XQ[19:0]}
N 160 330 180 330 {lab=INIT}
N 160 360 180 360 {lab=CLK}
N 720 500 740 500 {lab=XQO[19:0]}
N 540 480 560 480 {lab=OQ[22:3]}
N 550 560 560 560 {lab=VDD,VSS}
N 540 520 560 520 {lab=INIT}
N 540 540 560 540 {lab=CLKB}
N 720 520 740 520 {lab=XQN_[19:0]}
N 720 360 740 360 {lab=XRN_[19:0]}
N 540 340 560 340 {lab=ZR[19:0]}
N 540 380 560 380 {lab=CLKB}
N 540 360 560 360 {lab=INIT}
N 550 400 560 400 {lab=VDD,VSS}
N 540 320 560 320 {lab=OR[22:3]}
N 720 340 740 340 {lab=XRO[19:0]}
N 140 510 150 510 {lab=VDD,VSS}
N 210 490 230 490 {lab=ZR[19:0]}
N 540 500 560 500 {lab=ZR[19:0]}
N 210 580 230 580 {lab=CLKB}
N 140 600 150 600 {lab=VDD,VSS}
N 130 580 150 580 {lab=CLK}
N 160 150 180 150 {lab=VDD,VSS}
N 140 390 160 390 {lab=XRO[19:0]}
N 540 170 560 170 {lab=XR[19:0]}
N 540 190 560 190 {lab=XQ[19:0]}
N 540 210 560 210 {lab=RC[15:0][23:0]}
N 540 230 560 230 {lab=QC[15:0][23:0]}
N 540 250 560 250 {lab=VDD,VSS}
N 720 170 740 170 {lab=OR[23:0]}
N 720 190 740 190 {lab=OQ[23:0]}
N 720 210 740 210 {lab=OVFR}
N 720 230 740 230 {lab=OVFQ}
C {custom_devs/lab1_pin.sym} 180 210 0 1 {name=g1 lab=RC[15:0][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 180 0 1 {name=g2 lab=XR[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 420 0 0 {name=g3 lab=XQO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 300 0 1 {name=g4 lab=QC[15:0][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 270 0 1 {name=g5 lab=XQ[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 330 0 1 {name=g7 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 360 0 1 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 500 0 1 {name=g9 lab=XQO[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 480 0 0 {name=g10 lab=OQ[22:3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 560 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 520 0 0 {name=g12 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 540 0 0 {name=g13 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 520 0 1 {name=g14 lab=XQN_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 360 0 1 {name=g15 lab=XRN_[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 340 0 0 {name=g16 lab=ZR[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 380 0 0 {name=g17 lab=CLKB pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 360 0 0 {name=g18 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 400 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 320 0 0 {name=g20 lab=OR[22:3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 340 0 1 {name=g21 lab=XRO[19:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 140 510 0 0 {name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 490 0 1 {name=g34 lab=ZR[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 500 0 0 {name=g35 lab=ZR[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 580 0 1 {name=g36 lab=CLKB pinnumber=1}
C {custom_devs/lab_pin2.sym} 140 600 0 0 {name=g37 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 130 580 0 0 {name=g38 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 180 150 0 1 {name=g42 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 390 0 0 {name=g43 lab=XRO[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 160 180 0 0 {name=g44 lab=XR[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 210 0 0 {name=g45 lab=RC[15:0][23:0] pinnumber=0}
C {custom_devs/opin.sym} 160 420 0 0 {name=g46 lab=XQO[19:0] pinnumber=1}
C {custom_devs/ipin.sym} 160 270 0 0 {name=g47 lab=XQ[19:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 300 0 0 {name=g48 lab=QC[15:0][23:0] pinnumber=0}
C {custom_devs/ipin.sym} 160 330 0 0 {name=g50 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 160 360 0 0 {name=g51 lab=CLK pinnumber=0}
C {km_lib/sym/KM_REGS20.sym} 560 290 0 0 {name=REGR spiceprefix=X}
C {km_lib/sym/KM_REGS20.sym} 560 450 0 0 {name=REGQ spiceprefix=X}
C {km_lib/sym/KM_CMPLX_MULT4.sym} 560 140 0 0 {name=MLT spiceprefix=X}
C {diglib28/sym/TI_LO.sym} 150 460 0 0 {name=TILO[19:0] spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 150 550 0 0 {name=BUFC spiceprefix=X}
C {custom_devs/ipin.sym} 160 150 0 0 {name=g52 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 160 390 0 0 {name=g53 lab=XRO[19:0] pinnumber=1}
C {custom_devs/title.sym} 220 60 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 540 170 0 0 {name=g101 lab=XR[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 190 0 0 {name=g102 lab=XQ[19:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 210 0 0 {name=g103 lab=RC[15:0][23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 230 0 0 {name=g104 lab=QC[15:0][23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 540 250 0 0 {name=g105 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 170 0 1 {name=g106 lab=OR[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 190 0 1 {name=g107 lab=OQ[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 210 0 1 {name=g108 lab=OVFR pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 230 0 1 {name=g109 lab=OVFQ pinnumber=1}
