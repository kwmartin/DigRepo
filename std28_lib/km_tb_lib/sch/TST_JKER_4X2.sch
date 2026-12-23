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
N 410 390 430 390 {lab=VDD,VSS}
N 410 370 430 370 {lab=CLK}
N 410 350 430 350 {lab=INIT}
N 210 250 240 250 {lab=CLK}
N 210 190 250 190 {lab=VDD,VSS}
N 210 270 240 270 {lab=INIT}
N 200 310 220 310 {lab=QP1}
N 200 330 220 330 {lab=QN1}
N 410 310 430 310 {lab=INIT}
N 410 330 430 330 {lab=INIT}
N 210 230 240 230 {lab=CLK}
N 210 210 240 210 {lab=CLK}
N 830 310 870 310 {lab=QN2}
N 850 430 850 450 {lab=VSS}
N 850 310 850 330 {lab=QN2}
N 660 360 700 360 {lab=QP2}
N 680 360 680 380 {lab=QP2}
N 510 310 770 310 {lab=QP1}
N 510 330 560 330 {lab=QN1}
N 560 330 560 360 {lab=QN1}
N 560 360 600 360 {lab=QN1}
N 590 380 600 380 {lab=VDD,VSS}
N 760 330 770 330 {lab=VDD,VSS}
N 680 480 680 500 {lab=VSS}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab_pin2.sym} 410 390 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 370 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 350 0 0 {name=g3 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 270 0 1 {name=g1 lab=INIT
 pinnumber=1}
C {custom_devs/ipin.sym} 210 270 0 0 {name=g120 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 220 310 0 0 {name=g120 lab=QP1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 310 0 0 {name=g2 lab=QP1 pinnumber=1}
C {custom_devs/opin.sym} 220 330 0 0 {name=g120 lab=QN1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 330 0 0 {name=g2 lab=QN1 pinnumber=1}
C {diglib28/sym/JKER_4X2.sym} 430 280 0 0 {name=JKR1}
C {custom_devs/lab1_pin.sym} 410 310 0 0 {name=g6 lab=J pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 330 0 0 {name=g8 lab=K pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g9 lab=K pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g10 lab=K pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g11 lab=J pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g12 lab=J pinnumber=0}
C {diglib28/sym/IDL_INV1.sym} 770 280 0 0 {name=INV_IDL1  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 760 330 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 310 0 1 {name=g14 lab=QN2 pinnumber=1}
C {spice/sym/CAP.sym} 870 330 1 0 {name=CLD1 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 850 450 0 1 {name=g15 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 560 310 0 1 {name=l13 lab=QP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 330 0 1 {name=g16 lab=QN1 pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 600 330 0 0 {name=INV_IDL2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 590 380 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 360 0 1 {name=g27 lab=QP2 pinnumber=1}
C {spice/sym/CAP.sym} 700 380 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 680 500 0 1 {name=g4 lab=VSS pinnumber=1}
