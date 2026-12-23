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
N 840 620 860 620 {lab=E}
C {custom_devs/lab1_pin.sym} 860 620 0 1 {name=g1 lab=E pinnumber=1}
N 840 590 860 590 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 860 590 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
N 1020 820 1040 820 {lab=E}
C {custom_devs/lab1_pin.sym} 1020 820 0 0 {name=g3 lab=E pinnumber=1}
N 1080 660 1080 610 {lab=VDD}
N 1080 610 1080 590 {lab=VDD}
N 980 610 1080 610 {lab=VDD}
N 980 690 1040 690 {lab=VDD}
N 980 690 980 610 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1080 590 0 1 {name=g4 lab=VDD pinnumber=1}
N 1090 680 1110 680 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1110 680 0 1 {name=g5 lab=VDD pinnumber=1}
N 1080 870 1080 850 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1080 870 0 1 {name=g6 lab=VSS pinnumber=1}
N 1090 830 1110 830 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1110 830 0 1 {name=g7 lab=VSS pinnumber=1}
N 1080 760 1080 720 {lab=Z}
N 1080 790 1080 760 {lab=Z}
N 1080 760 1100 760 {lab=Z}
C {custom_devs/lab1_pin.sym} 1100 760 0 1 {name=g8 lab=Z pinnumber=1}
N 820 650 840 650 {lab=Z}
C {custom_devs/lab1_pin.sym} 820 650 0 0 {name=g9 lab=Z pinnumber=1}
C {devices/title.sym} 910 510 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 840 590 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 840 620 0 0 {name=g11 lab=E pinnumber=0}
C {spice/sym/PMOS.sym} 1040 660 0 0 {name=MP1 spiceprefix=N NF=1 WP1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' LP1='F1*3'}
C {spice/sym/NMOS.sym} 1040 790 0 0 {name=MN1 spiceprefix=N NF=1 WN1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' LN1='F1*3'}
C {devices/opin.sym} 840 650 0 0 {name=g12 lab=Z pinnumber=1}
