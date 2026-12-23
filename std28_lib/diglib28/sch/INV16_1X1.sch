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
N 780 730 800 730 {lab=IN}
C {custom_devs/lab1_pin.sym} 800 730 0 1 {name=g1 lab=IN pinnumber=1}
N 780 700 800 700 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 700 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 760 760 780 760 {lab=OUT}
C {custom_devs/lab1_pin.sym} 760 760 0 0 {name=g3 lab=OUT pinnumber=1}
N 1130 790 1150 790 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1150 790 0 1 {name=g4 lab=OUT pinnumber=1}
N 960 790 980 790 {lab=IN}
N 980 830 1010 830 {lab=IN}
N 980 830 980 790 {lab=IN}
N 980 790 980 750 {lab=IN}
N 980 750 1010 750 {lab=IN}
C {custom_devs/lab1_pin.sym} 960 790 0 0 {name=g5 lab=IN pinnumber=1}
N 1000 850 1010 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1000 850 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1090 900 1090 860 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1090 900 0 1 {name=g7 lab=VSS pinnumber=1}
N 1090 720 1090 700 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1090 700 0 1 {name=g8 lab=VDD pinnumber=1}
C {custom_devs/title.sym} 850 620 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 780 730 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/opin.sym} 780 760 0 0 {name=g10 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1010 720 0 0 {name=TARY[0:15] spiceprefix=X}
C {custom_devs/ipin.sym} 780 700 0 0 {name=g11 lab=VDD,VSS pinnumber=0}
