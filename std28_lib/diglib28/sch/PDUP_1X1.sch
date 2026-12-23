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
N 790 730 810 730 {lab=EN}
C {custom_devs/lab1_pin.sym} 810 730 0 1 {name=g1 lab=EN pinnumber=1}
N 790 700 810 700 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 810 700 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 970 750 990 750 {lab=EN}
C {custom_devs/lab1_pin.sym} 970 750 0 0 {name=g3 lab=EN pinnumber=1}
N 1040 740 1060 740 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1060 740 0 1 {name=g4 lab=VDD pinnumber=1}
N 1040 880 1060 880 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1060 880 0 1 {name=g5 lab=VSS pinnumber=1}
N 1030 720 1030 700 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1030 700 0 1 {name=g6 lab=VDD pinnumber=1}
N 930 930 1030 930 {lab=VSS}
N 930 930 930 870 {lab=VSS}
N 1030 950 1030 930 {lab=VSS}
N 1030 930 1030 900 {lab=VSS}
N 930 870 990 870 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1030 950 0 1 {name=g7 lab=VSS pinnumber=1}
N 1030 840 1030 780 {lab=Z}
C {custom_devs/lab1_pin.sym} 1030 810 0 1 {name=g8 lab=Z pinnumber=1}
N 770 760 790 760 {lab=Z}
C {custom_devs/lab1_pin.sym} 770 760 0 0 {name=g9 lab=Z pinnumber=1}
C {devices/title.sym} 860 620 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 790 700 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 790 730 0 0 {name=g11 lab=EN pinnumber=0}
C {spice/sym/NMOS.sym} 990 840 0 0 {name=MN1 spiceprefix=N NF=1 WN1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' LN1='F1*3'}
C {spice/sym/PMOS.sym} 990 720 0 0 {name=MP1 spiceprefix=N NF=1 WP1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' LP1='F1*3'}
C {devices/opin.sym} 790 760 0 0 {name=g12 lab=Z pinnumber=1}
