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
N 940 670 960 670 {lab=D[1:0]}
N 940 710 960 710 {lab=CLK}
N 950 730 960 730 {lab=VDD,VSS}
N 1040 670 1060 670 {lab=QP[1:0]}
N 940 690 960 690 {lab=INIT}
N 730 720 750 720 {lab=CLK}
N 730 630 750 630 {lab=VDD,VSS}
N 730 660 750 660 {lab=D[1:0]}
N 710 750 730 750 {lab=QP[1:0]}
N 730 690 750 690 {lab=INIT}
C {custom_devs/lab1_pin.sym} 940 670 0 0 {name=g1 lab=D[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 710 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 730 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 670 0 1 {name=g4 lab=QP[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 690 0 0 {name=g5 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 720 0 1 {name=g6 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 630 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 660 0 1 {name=g8 lab=D[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 750 0 0 {name=g9 lab=QP[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 690 0 1 {name=g10 lab=INIT pinnumber=1}
C {custom_devs/title.sym} 790 550 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 730 720 0 0 {name=g11 lab=CLK pinnumber=0}
C {diglib28/sym/REG_3X1.sym} 960 640 0 0 {name=RG[1:0] spiceprefix=X}
C {custom_devs/ipin.sym} 730 630 0 0 {name=g12 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 730 660 0 0 {name=g13 lab=D[1:0] pinnumber=0}
C {custom_devs/opin.sym} 730 750 0 0 {name=g14 lab=QP[1:0] pinnumber=1}
C {custom_devs/ipin.sym} 730 690 0 0 {name=g15 lab=INIT pinnumber=0}
