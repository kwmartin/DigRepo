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
N 210 290 240 290 {lab=CLK}
N 200 360 220 360 {lab=QP1}
N 200 380 220 380 {lab=QN1}
N 860 390 900 390 {lab=QN2}
N 880 510 880 530 {lab=VSS}
N 880 390 880 410 {lab=QN2}
N 210 270 240 270 {lab=INIT}
N 210 190 240 190 {lab=VDD,VSS}
N 690 440 730 440 {lab=QP2}
N 710 560 710 580 {lab=VSS}
N 710 440 710 460 {lab=QP2}
N 540 390 800 390 {lab=QP1}
N 540 410 590 410 {lab=QN1}
N 590 410 590 440 {lab=QN1}
N 590 440 630 440 {lab=QN1}
N 620 460 630 460 {lab=VDD,VSS}
N 790 410 800 410 {lab=VDD,VSS}
N 210 210 240 210 {lab=L}
N 440 470 460 470 {lab=VDD,VSS}
N 440 450 460 450 {lab=CLK}
N 440 430 460 430 {lab=INIT}
N 440 410 460 410 {lab=T}
N 440 390 460 390 {lab=D}
N 440 370 460 370 {lab=L}
N 210 230 240 230 {lab=D}
N 210 250 240 250 {lab=T}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 290 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 240 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 290 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 220 360 0 0 {name=g120 lab=QP1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 360 0 0 {name=g2 lab=QP1 pinnumber=1}
C {custom_devs/opin.sym} 220 380 0 0 {name=g120 lab=QN1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 380 0 0 {name=g2 lab=QN1 pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 800 360 0 0 {name=INV_IDL1  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 790 410 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 390 0 1 {name=g5 lab=QN2 pinnumber=1}
C {spice/sym/CAP.sym} 900 410 1 0 {name=CLD1 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 880 530 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 590 390 0 1 {name=l13 lab=QP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 410 0 1 {name=g14 lab=QN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 270 0 1 {name=g22 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 210 270 0 0 {name=g23 lab=INIT pinnumber=0}
C {diglib28/sym/IDL_INV1.sym} 630 410 0 0 {name=INV_IDL2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 620 460 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 440 0 1 {name=g27 lab=QP2 pinnumber=1}
C {spice/sym/CAP.sym} 730 460 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 710 580 0 1 {name=g28 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g3 lab=L pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g4 lab=L pinnumber=0}
C {diglib28/sym/TLDER_5X2.sym} 460 340 0 0 {name=DUT}
C {custom_devs/lab_pin2.sym} 440 470 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 450 0 0 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 430 0 0 {name=g9 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 410 0 0 {name=g10 lab=T pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 390 0 0 {name=g11 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 370 0 0 {name=g12 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g13 lab=D pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g15 lab=D pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g16 lab=T pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g17 lab=T pinnumber=0}
