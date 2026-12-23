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
N 60 350 70 350 {lab=VDD,VSS}
N 50 330 70 330 {lab=CLK}
N 130 330 150 330 {lab=INV0}
N 30 190 50 190 {lab=CLK}
N 30 220 50 220 {lab=VDD,VSS}
N 190 190 210 190 {lab=INV0}
N 190 370 200 370 {lab=VDD,VSS}
N 190 350 200 350 {lab=VDD}
N 290 360 300 360 {lab=VDD,VSS}
N 260 340 300 340 {lab=NAND0}
N 360 340 380 340 {lab=INV1}
N 150 330 200 330 {lab=INV0}
N 190 210 210 210 {lab=INV1}
N 190 230 210 230 {lab=NAND0}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/IDL_INV1.sym} 70 300 0 0 {name=INV_IDL IR=200u IF=200u k=2}
C {custom_devs/lab_pin2.sym} 60 350 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 50 330 0 0 {name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab_wire2.sym} 150 330 0 1 {name=l12 lab=INV0 pinnumber=1}
C {custom_devs/ipin.sym} 30 190 0 0 {name=p1 lab=CLK}
C {custom_devs/lab1_pin.sym} 50 190 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/opin.sym} 210 190 0 0 {name=p2 lab=INV0}
C {custom_devs/lab1_pin.sym} 190 190 0 0 {name=g2 lab=INV0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 50 220 0 1 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 30 220 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {diglib28/sym/NAND2_2X1.sym} 200 310 0 0 {name=NAND0}
C {custom_devs/lab_pin2.sym} 190 370 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 340 0 1 {name=g12 lab=INV1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 350 0 0 {name=p14 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 290 360 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 300 310 0 0 {name=INV1}
C {custom_devs/lab_wire2.sym} 280 340 0 1 {name=l2 lab=NAND0 pinnumber=1}
C {custom_devs/opin.sym} 210 210 0 0 {name=p3 lab=INV1}
C {custom_devs/lab1_pin.sym} 190 210 0 0 {name=g4 lab=INV1 pinnumber=1}
C {custom_devs/opin.sym} 210 230 0 0 {name=p4 lab=NAND0}
C {custom_devs/lab1_pin.sym} 190 230 0 0 {name=g5 lab=NAND0 pinnumber=1}
