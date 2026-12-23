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
N 210 100 240 100 {lab=VDD,VSS}
N 210 130 240 130 {lab=IN}
N 2000 120 2030 120 {lab=OUT}
N 1130 750 1160 750 {lab=OUT}
N 980 710 1010 710 {lab=IN}
N 980 710 980 750 {lab=IN}
N 980 750 980 790 {lab=IN}
N 980 790 1010 790 {lab=IN}
N 950 750 980 750 {lab=IN}
N 1000 810 1010 810 {lab=VDD,VSS}
N 1090 820 1090 840 {lab=VSS}
N 1090 660 1090 680 {lab=VDD}
C {custom_devs/lab_pin2.sym} 240 100 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 130 0 1 {name=g2 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 120 0 0 {name=g3 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 750 0 1 {name=g4 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 750 0 0 {name=g5 lab=IN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1000 810 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 840 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 660 0 1 {name=g8 lab=VDD pinnumber=1}
C {devices/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 210 130 0 0 {name=g9 lab=IN pinnumber=0}
C {devices/ipin.sym} 210 100 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 2030 120 0 0 {name=g11 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 1010 680 0 0 {name=TARY[0:1] spiceprefix=X NF=1 $ARRAY=2}
