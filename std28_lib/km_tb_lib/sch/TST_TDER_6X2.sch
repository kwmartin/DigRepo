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
N 210 310 240 310 {lab=CLK}
N 210 190 250 190 {lab=VDD,VSS}
N 210 340 240 340 {lab=INIT}
N 200 380 220 380 {lab=QP1}
N 200 410 220 410 {lab=QN1}
N 630 410 780 410 {lab=QP1}
N 840 410 880 410 {lab=QN2}
N 860 530 860 550 {lab=VSS}
N 860 410 860 430 {lab=QN2}
N 210 280 240 280 {lab=T}
N 530 490 550 490 {lab=CP}
N 530 470 550 470 {lab=INIT}
N 530 450 550 450 {lab=T}
N 530 510 550 510 {lab=CN}
N 530 430 550 430 {lab=LI}
N 530 410 550 410 {lab=L}
N 210 250 240 250 {lab=LI}
N 210 220 240 220 {lab=L}
N 630 430 680 430 {lab=QN1}
N 770 430 780 430 {lab=VDD,VSS}
N 540 530 550 530 {lab=VDD,VSS}
N 750 520 790 520 {lab=QP2}
N 770 640 770 660 {lab=VSS}
N 770 520 770 540 {lab=QP2}
N 680 540 690 540 {lab=VDD,VSS}
N 660 430 660 520 {lab=QN1}
N 660 520 690 520 {lab=QN1}
N 580 350 590 350 {lab=VDD,VSS}
N 570 330 590 330 {lab=CLK}
N 650 340 670 340 {lab=CN}
N 650 320 670 320 {lab=CP}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 310 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 310 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 340 0 1 {name=g1 lab=INIT
 pinnumber=1}
C {custom_devs/ipin.sym} 210 340 0 0 {name=g120 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 220 380 0 0 {name=g120 lab=QP1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 380 0 0 {name=g2 lab=QP1 pinnumber=1}
C {custom_devs/opin.sym} 220 410 0 0 {name=g120 lab=QN1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 410 0 0 {name=g2 lab=QN1 pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 780 380 0 0 {name=INV1  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 770 430 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 410 0 1 {name=g5 lab=QN2 pinnumber=1}
C {spice/sym/CAP.sym} 880 430 1 0 {name=CLD1 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 860 550 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 280 0 1 {name=g6 lab=T pinnumber=1}
C {custom_devs/ipin.sym} 210 280 0 0 {name=g8 lab=T pinnumber=0}
C {custom_devs/lab_wire2.sym} 670 410 0 1 {name=l13 lab=QP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 430 0 1 {name=g14 lab=QN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 490 0 0 {name=g4 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 470 0 0 {name=g13 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 450 0 0 {name=g15 lab=T pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 510 0 0 {name=g16 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 430 0 0 {name=g17 lab=LI pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 410 0 0 {name=g18 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g9 lab=LI pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g10 lab=LI pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 220 0 1 {name=g11 lab=L pinnumber=1}
C {custom_devs/ipin.sym} 210 220 0 0 {name=g12 lab=L pinnumber=0}
C {custom_devs/lab_pin2.sym} 540 530 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 690 490 0 0 {name=INV2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 680 540 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 520 0 1 {name=g22 lab=QP2 pinnumber=1}
C {spice/sym/CAP.sym} 790 540 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 770 660 0 1 {name=g23 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 580 350 0 0 {\{name=g23 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 590 300 0 0 {name=S1}
C {custom_devs/lab1_pin.sym} 570 330 0 0 {\{name=g28 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 320 0 1 {\{name=g21 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 340 0 1 {\{name=g24 lab=CN pinnumber=1}
C {diglib28/sym/TDER_6X2.sym} 550 380 0 0 {name=T1}
