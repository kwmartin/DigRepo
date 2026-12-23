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
N 930 1060 950 1060 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 950 1060 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 910 1090 930 1090 {lab=OUT}
C {custom_devs/lab1_pin.sym} 910 1090 0 0 {name=g2 lab=OUT pinnumber=1}
N 1110 1110 1130 1110 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1110 1110 0 0 {name=g3 lab=VDD pinnumber=1}
N 1330 1120 1340 1120 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1340 1120 0 1 {name=g4 lab=VSS pinnumber=1}
N 1320 1160 1320 1140 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1320 1160 0 1 {name=g5 lab=VSS pinnumber=1}
N 1210 1110 1280 1110 {lab=GN}
C {custom_devs/lab1_wire.sym} 1245 1110 0 0 {name=g6 lab=GN pinnumber=1}
N 1320 1080 1320 1060 {lab=OUT}
N 1320 1060 1340 1060 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1340 1060 0 1 {name=g7 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 930 1060 0 0 {name=g8 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 930 1090 0 0 {name=g9 lab=OUT pinnumber=1}
C {spice/sym/RES.sym} 1210 1090 0 1 {name=RG GNOISE=0 VALUE=50 TC1='-3.5E-4*1.0'}
C {spice/sym/NMOS.sym} 1280 1080 0 0 {name=MN1 spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {custom_devs/title.sym} 1000 980 0 0 {name=l1 author="Kenneth Martin"}
