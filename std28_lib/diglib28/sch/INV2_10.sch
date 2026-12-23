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
N 1310 840 1310 820 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1310 840 0 1 {name=g1 lab=VSS pinnumber=1}
N 1310 620 1310 600 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1310 600 0 1 {name=g2 lab=VDD pinnumber=1}
N 1190 720 1210 720 {lab=IN}
N 1210 650 1270 650 {lab=IN}
N 1210 790 1210 720 {lab=IN}
N 1210 790 1270 790 {lab=IN}
N 1210 720 1210 650 {lab=IN}
C {custom_devs/lab1_pin.sym} 1190 720 0 0 {name=g3 lab=IN pinnumber=1}
N 1320 800 1330 800 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1330 800 0 1 {name=g4 lab=VSS pinnumber=1}
N 1320 640 1330 640 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1330 640 0 1 {name=g5 lab=VDD pinnumber=1}
N 1310 760 1310 720 {lab=OUT}
N 1310 720 1310 680 {lab=OUT}
N 1310 720 1330 720 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1330 720 0 1 {name=g6 lab=OUT pinnumber=1}
N 1020 600 1040 600 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 600 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
N 1020 630 1040 630 {lab=IN}
C {custom_devs/lab1_pin.sym} 1040 630 0 1 {name=g8 lab=IN pinnumber=1}
N 1000 660 1020 660 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1000 660 0 0 {name=g9 lab=OUT pinnumber=1}
C {custom_devs/title.sym} 1090 520 0 0 {name=l1 author="Kenneth Martin"}
C {spice/sym/PMOS.sym} 1270 620 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' NF=1}
C {spice/sym/NMOS.sym} 1270 760 0 0 {name=MN1 spiceprefix=N WN1='F1*10' AD='F1*J1*10' AS='F1*J1*10' PD='J1*2+F1*10' PS='J1*2+F1*10' NF=1 LN1='F1*1.0'}
C {custom_devs/ipin.sym} 1020 630 0 0 {name=g10 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 1020 600 0 0 {name=g11 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 1020 660 0 0 {name=g12 lab=OUT pinnumber=1}
