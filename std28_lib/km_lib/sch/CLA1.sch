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
N 190 300 210 300 {lab=B}
N 190 240 220 240 {lab=VDD,VSS}
N 190 270 210 270 {lab=A}
N 190 430 200 430 {lab=P}
N 190 400 200 400 {lab=G}
N 190 490 200 490 {lab=CO}
N 190 460 200 460 {lab=S}
N 590 390 600 390 {lab=VDD,VSS}
N 580 350 600 350 {lab=A}
N 580 370 600 370 {lab=B}
N 640 360 660 360 {lab=P}
N 650 240 670 240 {lab=G}
N 580 250 600 250 {lab=B}
N 580 230 600 230 {lab=A}
N 590 270 600 270 {lab=VDD,VSS}
N 520 530 540 530 {lab=B}
N 520 510 540 510 {lab=A}
N 530 550 540 550 {lab=VDD,VSS}
N 520 490 540 490 {lab=CI}
N 190 330 210 330 {lab=CI}
N 640 490 660 490 {lab=S}
N 640 510 660 510 {lab=CO}
C {custom_devs/lab1_pin.sym} 210 300 0 1 {\{name=g1 lab=B pinnumber=1}
C {custom_devs/lab_pin2.sym} 220 240 0 1 {\{name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 210 270 0 1 {\{name=g3 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 430 0 0 {\{name=g4 lab=P pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 400 0 0 {\{name=g5 lab=G pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 490 0 0 {\{name=g6 lab=CO pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 460 0 0 {\{name=g7 lab=S pinnumber=1}
C {custom_devs/lab_pin2.sym} 590 390 0 0 {\{name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 580 350 0 0 {\{name=g9 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 580 370 0 0 {\{name=g10 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 360 0 1 {\{name=g11 lab=P pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 240 0 1 {\{name=g12 lab=G pinnumber=1}
C {custom_devs/lab1_pin.sym} 580 250 0 0 {\{name=g13 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 580 230 0 0 {\{name=g14 lab=A pinnumber=1}
C {custom_devs/lab_pin2.sym} 590 270 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 530 0 0 {\{name=g16 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 510 0 0 {\{name=g17 lab=A pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 550 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 490 0 0 {\{name=g19 lab=CI pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 510 0 1 {\{name=g20 lab=CO pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 490 0 1 {\{name=g21 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 210 330 0 1 {\{name=g22 lab=CI pinnumber=1}
C {custom_devs/title.sym} 200 90 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 190 240 0 0 {\{name=g23 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 190 270 0 0 {\{name=g24 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 190 300 0 0 {\{name=g25 lab=B pinnumber=0}
C {custom_devs/opin.sym} 200 400 0 0 {\{name=g26 lab=G pinnumber=1}
C {custom_devs/opin.sym} 200 430 0 0 {\{name=g27 lab=P pinnumber=1}
C {custom_devs/opin.sym} 200 460 0 0 {\{name=g28 lab=S pinnumber=1}
C {custom_devs/opin.sym} 200 490 0 0 {\{name=g29 lab=CO pinnumber=1}
C {diglib28/sym/OR2_2X1.sym} 600 330 0 0 {name=OR1}
C {diglib28/sym/AND2_2X1.sym} 600 210 0 0 {name=AND1}
C {diglib28/sym/FADDR_3X2.sym} 540 460 0 0 {name=FADDR1}
C {custom_devs/ipin.sym} 190 330 0 0 {\{name=g30 lab=CI pinnumber=0}
