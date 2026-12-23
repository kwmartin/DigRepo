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
N 900 550 920 550 {lab=GP1}
C {custom_devs/lab1_pin.sym} 920 550 0 1 {name=g1 lab=GP1 pinnumber=1}
N 1120 560 1130 560 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1130 560 0 1 {name=g2 lab=VDDA pinnumber=1}
N 1120 660 1130 660 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1130 660 0 1 {name=g3 lab=VDDA pinnumber=1}
N 1110 640 1110 620 {lab=SP2}
N 1110 620 1130 620 {lab=SP2}
N 1110 620 1110 600 {lab=SP2}
C {custom_devs/lab1_pin.sym} 1130 620 0 1 {name=g4 lab=SP2 pinnumber=1}
N 1110 540 1110 520 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1110 520 0 1 {name=g5 lab=VDDA pinnumber=1}
N 1050 570 1070 570 {lab=GP1}
C {custom_devs/lab1_pin.sym} 1050 570 0 0 {name=g6 lab=GP1 pinnumber=1}
N 900 580 920 580 {lab=GP2}
C {custom_devs/lab1_pin.sym} 920 580 0 1 {name=g7 lab=GP2 pinnumber=1}
N 1050 670 1070 670 {lab=GP2}
C {custom_devs/lab1_pin.sym} 1050 670 0 0 {name=g8 lab=GP2 pinnumber=1}
N 880 610 900 610 {lab=SP2}
C {custom_devs/lab1_pin.sym} 880 610 0 0 {name=g9 lab=SP2 pinnumber=1}
N 900 520 920 520 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 920 520 0 1 {name=g10 lab=VDDA pinnumber=1}
N 1110 720 1110 700 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1110 720 0 1 {name=g11 lab=VDDA pinnumber=1}
C {custom_devs/title.sym} 1000 440 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 900 550 0 0 {name=g12 lab=GP1 pinnumber=0}
C {spice/sym/PMOS.sym} 1070 640 0 0 {name=MP2 spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/PMOS.sym} 1070 540 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {custom_devs/ipin.sym} 900 580 0 0 {name=g13 lab=GP2 pinnumber=0}
C {custom_devs/iopin.sym} 900 610 0 0 {name=g14 lab=SP2 pinnumber=1}
C {custom_devs/ipin.sym} 900 520 0 0 {name=g15 lab=VDDA pinnumber=0}
