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
N 220 320 250 320 {lab=CLK}
N 220 240 260 240 {lab=VDD,VSS}
N 220 360 250 360 {lab=INIT}
N 230 400 250 400 {lab=QP1}
N 230 440 250 440 {lab=QN1}
N 820 250 840 250 {lab=VDD,VSS}
N 690 230 840 230 {lab=QP1}
N 900 230 940 230 {lab=QN2}
N 920 350 920 370 {lab=VSS}
N 920 230 920 250 {lab=QN2}
N 220 280 250 280 {lab=T}
N 590 290 610 290 {lab=VDD,VSS}
N 590 270 610 270 {lab=CLK}
N 590 250 610 250 {lab=INIT}
N 590 230 610 230 {lab=T}
N 690 250 710 250 {lab=QN1}
C {custom_devs/title.sym} 200 120 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 250 320 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 260 240 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 220 320 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 220 240 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 250 360 0 1 {name=g1 lab=INIT
 pinnumber=1}
C {custom_devs/ipin.sym} 220 360 0 0 {name=g120 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 250 400 0 0 {name=g120 lab=QP1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 400 0 0 {name=g2 lab=QP1 pinnumber=1}
C {custom_devs/opin.sym} 250 440 0 0 {name=g120 lab=QN1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 440 0 0 {name=g2 lab=QN1 pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 840 200 0 0 {name=INV_IDL  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 820 250 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 230 0 1 {name=g5 lab=QN2 pinnumber=1}
C {spice/sym/CAP.sym} 940 250 1 0 {name=CLD spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 920 370 0 1 {name=g7 lab=VSS pinnumber=1}
C {diglib28/sym/TR_3X2.sym} 610 200 0 0 {name=T1}
C {custom_devs/lab1_pin.sym} 250 280 0 1 {name=g6 lab=T pinnumber=1}
C {custom_devs/ipin.sym} 220 280 0 0 {name=g8 lab=T pinnumber=0}
C {custom_devs/lab_pin2.sym} 590 290 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 270 0 0 {name=g10 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 250 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 230 0 0 {name=g12 lab=T pinnumber=1}
C {custom_devs/lab_wire2.sym} 730 230 0 1 {name=l13 lab=QP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 250 0 1 {name=g14 lab=QN1 pinnumber=1}
