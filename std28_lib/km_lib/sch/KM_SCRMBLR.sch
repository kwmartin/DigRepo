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
N 460 750 480 750 {lab=OP,ON}
N 480 660 500 660 {lab=DIN}
N 480 690 500 690 {lab=INIT}
N 1100 680 1190 680 {lab=EXNR1}
N 1180 720 1190 720 {lab=VDD,VSS}
N 1170 700 1190 700 {lab=DIN}
N 1270 690 1360 690 {lab=EXR2}
N 480 720 500 720 {lab=CLK}
N 1340 730 1360 730 {lab=CLK}
N 1340 710 1360 710 {lab=INIT}
N 1350 750 1360 750 {lab=VDD,VSS}
N 1440 710 1460 710 {lab=ON}
N 1440 690 1460 690 {lab=OP}
N 810 690 830 690 {lab=QN[0:16]}
N 710 710 730 710 {lab=CLK}
N 720 730 730 730 {lab=VDD,VSS}
N 710 670 730 670 {lab=EXR2,QP[0:15]}
N 810 670 830 670 {lab=QP[0:16]}
N 710 690 730 690 {lab=INIT}
N 1000 670 1020 670 {lab=QP[13]}
N 1010 710 1020 710 {lab=VDD,VSS}
N 1000 690 1020 690 {lab=QP[16]}
N 480 630 500 630 {lab=VDD,VSS}
C {custom_devs/lab1_pin.sym} 460 750 0 0 {name=g1 lab=OP,ON pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 660 0 1 {name=g2 lab=DIN pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 690 0 1 {name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab1_wire.sym} 1155 680 0 0 {name=g4 lab=EXNR1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1180 720 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1170 700 0 0 {name=g6 lab=DIN pinnumber=1}
C {custom_devs/lab1_wire.sym} 1315 690 0 0 {name=g7 lab=EXR2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 720 0 1 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 730 0 0 {name=g9 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 710 0 0 {name=g10 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1350 750 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1460 710 0 1 {name=g12 lab=ON pinnumber=1}
C {custom_devs/lab1_pin.sym} 1460 690 0 1 {name=g13 lab=OP pinnumber=1}
C {custom_devs/lab1_pin.sym} 830 690 0 1 {name=g14 lab=QN[0:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 710 0 0 {name=g15 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 720 730 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 670 0 0 {name=g17 lab=EXR2,QP[0:15] pinnumber=1}
C {custom_devs/lab1_pin.sym} 830 670 0 1 {name=g18 lab=QP[0:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 690 0 0 {name=g19 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 670 0 0 {name=g20 lab=QP[13] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1010 710 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1000 690 0 0 {name=g22 lab=QP[16] pinnumber=1}
C {custom_devs/lab_pin2.sym} 500 630 0 1 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 480 660 0 0 {name=g24 lab=DIN pinnumber=0}
C {custom_devs/opin.sym} 480 750 0 0 {name=g25 lab=OP,ON pinnumber=1}
C {custom_devs/ipin.sym} 480 690 0 0 {name=g26 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 480 720 0 0 {name=g27 lab=CLK pinnumber=0}
C {diglib28/sym/EXOR1_2X1.sym} 1190 660 0 0 {name=EXOR2 spiceprefix=X}
C {diglib28/sym/DR_3X2.sym} 1360 660 0 0 {name=DR17 spiceprefix=X}
C {custom_devs/title.sym} 570 550 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/EXNOR1_2X1.sym} 1020 650 0 0 {name=EXNOR1 spiceprefix=X}
C {diglib28/sym/DR_3X2.sym} 730 640 0 0 {name=DR[0:16] spiceprefix=X}
C {custom_devs/ipin.sym} 480 630 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
