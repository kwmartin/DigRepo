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
N 730 680 750 680 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 750 680 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 710 710 730 710 {lab=OUT}
C {custom_devs/lab1_pin.sym} 710 710 0 0 {name=g2 lab=OUT pinnumber=1}
N 1090 780 1090 760 {lab=OUT}
N 1090 780 1110 780 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1110 780 0 1 {name=g3 lab=OUT pinnumber=1}
N 1090 700 1090 680 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1090 680 0 1 {name=g4 lab=VDD pinnumber=1}
N 1100 720 1110 720 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1110 720 0 1 {name=g5 lab=VDD pinnumber=1}
N 910 730 930 730 {lab=VSS}
C {custom_devs/lab_pin2.sym} 910 730 0 0 {name=g6 lab=VSS pinnumber=1}
N 1010 730 1050 730 {lab=GP}
C {custom_devs/lab1_wire.sym} 1040 730 0 0 {name=g7 lab=GP pinnumber=1}
C {custom_devs/ipin.sym} 730 680 0 0 {name=g8 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 730 710 0 0 {name=g9 lab=OUT pinnumber=1}
C {spice/sym/PMOS.sym} 1050 700 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/RES.sym} 1010 710 0 1 {name=RG GNOISE=0 VALUE=50 TC1='-3.5E-4*1.0'}
C {custom_devs/title.sym} 800 600 0 0 {name=l1 author="Kenneth Martin"}
