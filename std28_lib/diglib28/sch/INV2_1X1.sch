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
N 780 660 800 660 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 660 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 780 690 800 690 {lab=IN}
C {custom_devs/lab1_pin.sym} 800 690 0 1 {name=g2 lab=IN pinnumber=1}
N 760 720 780 720 {lab=OUT}
C {custom_devs/lab1_pin.sym} 760 720 0 0 {name=g3 lab=OUT pinnumber=1}
N 1130 750 1150 750 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1150 750 0 1 {name=g4 lab=OUT pinnumber=1}
N 980 710 1010 710 {lab=IN}
N 980 750 980 710 {lab=IN}
N 980 790 980 750 {lab=IN}
N 980 790 1010 790 {lab=IN}
N 960 750 980 750 {lab=IN}
C {custom_devs/lab1_pin.sym} 960 750 0 0 {name=g5 lab=IN pinnumber=1}
N 1000 810 1010 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1000 810 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1090 860 1090 820 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1090 860 0 1 {name=g7 lab=VSS pinnumber=1}
N 1090 680 1090 660 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1090 660 0 1 {name=g8 lab=VDD pinnumber=1}
C {custom_devs/title.sym} 850 580 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 780 690 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 780 660 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 780 720 0 0 {name=g11 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1010 680 0 0 {name=TARY[0:1] spiceprefix=X}
