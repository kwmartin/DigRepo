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
N 200 110 230 110 {lab=IN}
N 200 80 230 80 {lab=VDD,VSS}
N 1990 130 2020 130 {lab=OUT}
N 1080 1030 1110 1030 {lab=OUT}
N 930 990 960 990 {lab=IN}
N 930 990 930 1030 {lab=IN}
N 900 1030 930 1030 {lab=IN}
N 930 1030 930 1070 {lab=IN}
N 930 1070 960 1070 {lab=IN}
N 950 1090 960 1090 {lab=VDD,VSS}
N 1040 1100 1040 1120 {lab=VSS}
N 1040 940 1040 960 {lab=VDD}
C {custom_devs/lab1_pin.sym} 230 110 0 1 {name=g1 lab=IN pinnumber=1}
C {custom_devs/lab_pin2.sym} 230 80 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1990 130 0 0 {name=g3 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 1030 0 1 {name=g4 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 1030 0 0 {name=g5 lab=IN pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 1090 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1040 1120 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1040 940 0 1 {name=g8 lab=VDD pinnumber=1}
C {devices/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 200 110 0 0 {name=g9 lab=IN pinnumber=0}
C {devices/opin.sym} 2020 130 0 0 {name=g10 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY1_12.sym} 960 960 0 0 {name=TARY[0:11] spiceprefix=X NF=1 $ARRAY=12}
C {devices/ipin.sym} 200 80 0 0 {name=g11 lab=VDD,VSS pinnumber=0}
