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
N 720 700 740 700 {lab=IN}
C {custom_devs/lab1_pin.sym} 740 700 0 1 {name=g1 lab=IN pinnumber=1}
N 720 670 740 670 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 670 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 700 730 720 730 {lab=OUT}
C {custom_devs/lab1_pin.sym} 700 730 0 0 {name=g3 lab=OUT pinnumber=1}
N 1070 760 1090 760 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1090 760 0 1 {name=g4 lab=OUT pinnumber=1}
N 900 760 920 760 {lab=IN}
N 920 800 950 800 {lab=IN}
N 920 800 920 760 {lab=IN}
N 920 760 920 720 {lab=IN}
N 920 720 950 720 {lab=IN}
C {custom_devs/lab1_pin.sym} 900 760 0 0 {name=g5 lab=IN pinnumber=1}
N 940 820 950 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 940 820 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1030 870 1030 830 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1030 870 0 1 {name=g7 lab=VSS pinnumber=1}
N 1030 690 1030 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1030 670 0 1 {name=g8 lab=VDD pinnumber=1}
C {custom_devs/title.sym} 790 590 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 720 700 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/opin.sym} 720 730 0 0 {name=g10 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 950 690 0 0 {name=TARY[0:3] spiceprefix=X}
C {custom_devs/ipin.sym} 720 670 0 0 {name=g11 lab=VDD,VSS pinnumber=0}
