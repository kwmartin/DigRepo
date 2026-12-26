v {xschem version=3.4.8RC file_version=1.3
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
F {}
E {}
N 250 630 270 630 {lab=INIT}
C {custom_devs/lab1_pin.sym} 270 630 0 1 {name=g1 lab=INIT pinnumber=1}
N 250 660 270 660 {lab=CLK}
C {custom_devs/lab1_pin.sym} 270 660 0 1 {name=g2 lab=CLK pinnumber=1}
N 770 810 790 810 {lab=RLI[23:0]}
C {custom_devs/lab1_pin.sym} 770 810 0 0 {name=g3 lab=RLI[23:0] pinnumber=1}
N 770 790 790 790 {lab=SWAPB}
C {custom_devs/lab1_pin.sym} 770 790 0 0 {name=g4 lab=SWAPB pinnumber=1}
N 770 670 790 670 {lab=QDI[23:0]}
C {custom_devs/lab1_pin.sym} 770 670 0 0 {name=g5 lab=QDI[23:0] pinnumber=1}
N 780 710 790 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 780 710 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 770 650 790 650 {lab=SWAPB}
C {custom_devs/lab1_pin.sym} 770 650 0 0 {name=g7 lab=SWAPB pinnumber=1}
N 770 690 790 690 {lab=RLI[23:0]}
C {custom_devs/lab1_pin.sym} 770 690 0 0 {name=g8 lab=RLI[23:0] pinnumber=1}
N 770 830 790 830 {lab=QDI[23:0]}
C {custom_devs/lab1_pin.sym} 770 830 0 0 {name=g9 lab=QDI[23:0] pinnumber=1}
N 780 850 790 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 780 850 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 910 790 930 790 {lab=QDO[23:0]}
C {custom_devs/lab1_pin.sym} 930 790 0 1 {name=g11 lab=QDO[23:0] pinnumber=1}
N 910 650 930 650 {lab=RLO[23:0]}
C {custom_devs/lab1_pin.sym} 930 650 0 1 {name=g12 lab=RLO[23:0] pinnumber=1}
N 250 600 270 600 {lab=SWAP}
C {custom_devs/lab1_pin.sym} 270 600 0 1 {name=g13 lab=SWAP pinnumber=1}
N 480 550 500 550 {lab=SWAP}
C {custom_devs/lab1_pin.sym} 480 550 0 0 {name=g14 lab=SWAP pinnumber=1}
N 490 570 500 570 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 490 570 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 560 550 580 550 {lab=SWAPB}
C {custom_devs/lab1_pin.sym} 580 550 0 1 {name=g16 lab=SWAPB pinnumber=1}
N 250 510 270 510 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 270 510 0 1 {name=g17 lab=VDD,VSS pinnumber=1}
N 250 540 270 540 {lab=RLI[23:0]}
C {custom_devs/lab1_pin.sym} 270 540 0 1 {name=g18 lab=RLI[23:0] pinnumber=1}
N 230 690 250 690 {lab=RLO[23:0]}
C {custom_devs/lab1_pin.sym} 230 690 0 0 {name=g19 lab=RLO[23:0] pinnumber=1}
N 230 720 250 720 {lab=QDO[23:0]}
C {custom_devs/lab1_pin.sym} 230 720 0 0 {name=g20 lab=QDO[23:0] pinnumber=1}
N 250 570 270 570 {lab=QDI[23:0]}
C {custom_devs/lab1_pin.sym} 270 570 0 1 {name=g21 lab=QDI[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 250 630 0 0 {name=g22 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 250 660 0 0 {name=g23 lab=CLK pinnumber=0}
C {km_lib/sym/KM_MX_2X24.sym} 790 760 0 0 {name=QDSW spiceprefix=X}
C {km_lib/sym/KM_MX_2X24.sym} 790 620 0 0 {name=RLSW spiceprefix=X}
C {custom_devs/ipin.sym} 250 600 0 0 {name=g24 lab=SWAP pinnumber=0}
C {diglib28/sym/BUF8_1X1.sym} 500 520 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/ipin.sym} 250 510 0 0 {name=g25 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 250 540 0 0 {name=g26 lab=RLI[23:0] pinnumber=0}
C {custom_devs/opin.sym} 250 690 0 0 {name=g27 lab=RLO[23:0] pinnumber=1}
C {custom_devs/opin.sym} 250 720 0 0 {name=g28 lab=QDO[23:0] pinnumber=1}
C {custom_devs/ipin.sym} 250 570 0 0 {name=g29 lab=QDI[23:0] pinnumber=0}
C {custom_devs/title.sym} 290 430 0 0 {name=l1 author="Kenneth Martin"}
