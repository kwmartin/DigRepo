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
N 210 230 240 230 {lab=IN}
N 210 190 250 190 {lab=VDD,VSS}
N 210 210 240 210 {lab=E}
N 510 290 530 290 {lab=E}
N 510 310 530 310 {lab=IN}
N 520 330 530 330 {lab=VDD,VSS}
N 840 300 880 300 {lab=OPN}
N 860 420 860 440 {lab=VSS}
N 860 300 860 320 {lab=OPN}
N 770 320 780 320 {lab=VDD,VSS}
N 700 400 740 400 {lab=ONP}
N 720 520 720 540 {lab=VSS}
N 720 400 720 420 {lab=ONP}
N 630 420 640 420 {lab=VDD,VSS}
N 590 300 780 300 {lab=OP}
N 590 320 620 320 {lab=ON}
N 620 320 620 400 {lab=ON}
N 620 400 640 400 {lab=ON}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g1 lab=IN pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g120 lab=IN pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g6 lab=E pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g8 lab=E pinnumber=0}
C {diglib28/sym/SE2DIFF_1X2.sym} 530 280 0 0 {name=SE2DIFF}
C {custom_devs/lab1_pin.sym} 510 290 0 0 {name=g3 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 310 0 0 {name=g4 lab=IN pinnumber=1}
C {custom_devs/lab_pin2.sym} 520 330 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 780 270 0 0 {name=INV_IDL1  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 770 320 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 300 0 1 {name=g16 lab=OPN pinnumber=1}
C {spice/sym/CAP.sym} 880 320 1 0 {name=CLD1 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 860 440 0 1 {name=g17 lab=VSS pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 640 370 0 0 {name=INV_IDL2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 630 420 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 400 0 1 {name=g7 lab=ONP pinnumber=1}
C {spice/sym/CAP.sym} 740 420 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 720 540 0 1 {name=g9 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 660 300 0 0 {name=l2 sig_type=std_logic lab=OP}
C {custom_devs/lab_wire2.sym} 620 320 0 0 {name=l3 sig_type=std_logic lab=ON}
