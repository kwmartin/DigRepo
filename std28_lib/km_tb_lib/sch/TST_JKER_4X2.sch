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
N 360 270 380 270 {lab=VDD,VSS}
N 360 250 380 250 {lab=CLK}
N 360 230 380 230 {lab=INIT}
N 130 200 160 200 {lab=CLK}
N 130 140 170 140 {lab=VDD,VSS}
N 130 220 160 220 {lab=INIT}
N 120 250 140 250 {lab=QP1}
N 120 270 140 270 {lab=QN1}
N 360 190 380 190 {lab=INIT}
N 360 210 380 210 {lab=INIT}
N 130 180 160 180 {lab=CLK}
N 130 160 160 160 {lab=CLK}
N 780 190 820 190 {lab=QN2}
N 800 310 800 330 {lab=VSS}
N 800 190 800 210 {lab=QN2}
N 610 240 650 240 {lab=QP2}
N 630 240 630 260 {lab=QP2}
N 460 190 720 190 {lab=QP1}
N 460 210 510 210 {lab=QN1}
N 510 210 510 240 {lab=QN1}
N 510 240 550 240 {lab=QN1}
N 540 260 550 260 {lab=VDD,VSS}
N 710 210 720 210 {lab=VDD,VSS}
N 630 360 630 380 {lab=VSS}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab_pin2.sym} 360 270 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 250 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 230 0 0 {name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 200 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 170 140 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 130 200 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 130 140 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 160 220 0 1 {name=g1 lab=INIT
 pinnumber=1}
C {custom_devs/ipin.sym} 130 220 0 0 {name=g120 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 140 250 0 0 {name=g120 lab=QP1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 120 250 0 0 {name=g2 lab=QP1 pinnumber=1}
C {custom_devs/opin.sym} 140 270 0 0 {name=g120 lab=QN1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 120 270 0 0 {name=g2 lab=QN1 pinnumber=1}
C {diglib28/sym/JKER_4X2.sym} 380 160 0 0 {name=JKR1}
C {custom_devs/lab1_pin.sym} 360 190 0 0 {name=g6 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 210 0 0 {name=g8 lab=K pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 180 0 1 {name=g9 lab=K pinnumber=1}
C {custom_devs/ipin.sym} 130 180 0 0 {name=g10 lab=K pinnumber=0}
C {custom_devs/lab1_pin.sym} 160 160 0 1 {name=g11 lab=J pinnumber=1}
C {custom_devs/ipin.sym} 130 160 0 0 {name=g12 lab=J pinnumber=0}
C {diglib28/sym/IDL_INV1.sym} 720 160 0 0 {name=INV_IDL1  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 710 210 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 820 190 0 1 {name=g14 lab=QN2 pinnumber=1}
C {spice/sym/CAP.sym} 820 210 1 0 {name=CLD1 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 800 330 0 1 {name=g15 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 510 190 0 1 {name=l13 lab=QP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 210 0 1 {name=g16 lab=QN1 pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 550 210 0 0 {name=INV_IDL2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 540 260 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 240 0 1 {name=g27 lab=QP2 pinnumber=1}
C {spice/sym/CAP.sym} 650 260 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 630 380 0 1 {name=g4 lab=VSS pinnumber=1}
