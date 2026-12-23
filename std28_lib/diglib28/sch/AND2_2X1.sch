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
N 670 760 690 760 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 690 760 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 670 820 690 820 {lab=B}
C {custom_devs/lab1_pin.sym} 690 820 0 1 {name=g2 lab=B pinnumber=1}
N 670 790 690 790 {lab=A}
C {custom_devs/lab1_pin.sym} 690 790 0 1 {name=g3 lab=A pinnumber=1}
N 650 850 670 850 {lab=OUT}
C {custom_devs/lab1_pin.sym} 650 850 0 0 {name=g4 lab=OUT pinnumber=1}
N 890 830 900 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 890 830 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
N 880 790 900 790 {lab=A}
C {custom_devs/lab1_pin.sym} 880 790 0 0 {name=g6 lab=A pinnumber=1}
N 1050 820 1060 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1050 850 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
N 1120 800 1140 800 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1140 800 0 1 {name=g8 lab=OUT pinnumber=1}
N 880 810 900 810 {lab=B}
C {custom_devs/lab1_pin.sym} 880 810 0 0 {name=g9 lab=B pinnumber=1}
N 960 800 1060 800 {lab=N0}
C {custom_devs/lab1_wire.sym} 1010 800 0 0 {name=g10 lab=N0 pinnumber=1}
C {custom_devs/title.sym} 740 680 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 670 760 0 0 {name=g11 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 670 790 0 0 {name=g12 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 670 820 0 0 {name=g13 lab=B pinnumber=0}
C {custom_devs/opin.sym} 670 850 0 0 {name=g14 lab=OUT pinnumber=1}
C {diglib28/sym/NAND2_2X1.sym} 900 770 0 0 {name=NAND spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1060 770 0 0 {name=INV spiceprefix=X}
N 1050 820 1050 850 {lab=VDD,VSS}
