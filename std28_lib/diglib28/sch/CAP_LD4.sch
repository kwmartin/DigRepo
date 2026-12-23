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
N 1140 920 1140 920 {lab=VSS}
N 1160 880 1170 880 {lab=VSS}
N 1170 920 1170 880 {lab=VSS}
N 1140 920 1170 920 {lab=VSS}
N 1090 920 1090 880 {lab=VSS}
N 1090 920 1140 920 {lab=VSS}
N 1140 920 1140 890 {lab=VSS}
N 1140 940 1140 920 {lab=VSS}
N 1090 880 1100 880 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1140 940 0 1 {name=g1 lab=VSS pinnumber=1}
N 930 610 950 610 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 950 610 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 1140 630 1140 610 {lab=VDD}
N 1140 660 1140 630 {lab=VDD}
N 1090 630 1140 630 {lab=VDD}
N 1090 670 1100 670 {lab=VDD}
N 1160 670 1170 670 {lab=VDD}
N 1140 630 1170 630 {lab=VDD}
N 1170 670 1170 630 {lab=VDD}
N 1090 670 1090 630 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1140 610 0 1 {name=g3 lab=VDD pinnumber=1}
N 1110 780 1130 780 {lab=PH}
N 1130 840 1130 780 {lab=PH}
N 1130 780 1130 710 {lab=PH}
C {custom_devs/lab1_pin.sym} 1110 780 0 0 {name=g4 lab=PH pinnumber=1}
N 930 640 950 640 {lab=PH}
C {custom_devs/lab1_pin.sym} 950 640 0 1 {name=g5 lab=PH pinnumber=1}
C {devices/title.sym} 1000 530 0 0 {name=l1 author="Kenneth Martin"}
C {spice/sym/NMOS.sym} 1100 840 3 1 {name=MN_1 spiceprefix=N WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0' NF=4}
C {devices/ipin.sym} 930 640 0 0 {name=g6 lab=PH pinnumber=0}
C {devices/ipin.sym} 930 610 0 0 {name=g7 lab=VDD,VSS pinnumber=0}
C {spice/sym/PMOS.sym} 1100 710 3 0 {name=MP_2 spiceprefix=N LP1='F1*1.0' WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' NF=4}
