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
N 500 610 520 610 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 520 610 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 500 640 520 640 {lab=DP,DN}
C {custom_devs/lab1_pin.sym} 520 640 0 1 {name=g2 lab=DP,DN pinnumber=1}
N 480 700 500 700 {lab=QP,QN}
C {custom_devs/lab1_pin.sym} 480 700 0 0 {name=g3 lab=QP,QN pinnumber=1}
N 500 670 520 670 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 520 670 0 1 {name=g4 lab=CP,CN pinnumber=1}
N 1440 670 1450 670 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1440 670 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
N 1230 650 1450 650 {lab=L1P,L1N}
C {custom_devs/lab1_wire.sym} 1340 650 0 0 {name=g6 lab=L1P,L1N pinnumber=1}
N 1510 650 1530 650 {lab=QP,QN}
C {custom_devs/lab1_pin.sym} 1530 650 0 1 {name=g7 lab=QP,QN pinnumber=1}
N 710 650 730 650 {lab=DP,DN}
C {custom_devs/lab1_pin.sym} 710 650 0 0 {name=g8 lab=DP,DN pinnumber=1}
N 710 670 730 670 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 710 670 0 0 {name=g9 lab=CP,CN pinnumber=1}
N 1090 670 1110 670 {lab=CN,CP}
C {custom_devs/lab1_pin.sym} 1090 670 0 0 {name=g10 lab=CN,CP pinnumber=1}
N 850 650 1110 650 {lab=L0P,L0N}
C {custom_devs/lab1_wire.sym} 975 650 0 0 {name=g11 lab=L0P,L0N pinnumber=1}
N 720 690 730 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 720 690 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
N 1100 690 1110 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1100 690 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {devices/title.sym} 570 530 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 500 610 0 0 {name=g14 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 500 640 0 0 {name=g15 lab=DP,DN pinnumber=0}
C {devices/opin.sym} 500 700 0 0 {name=g16 lab=QP,QN pinnumber=1}
C {devices/ipin.sym} 500 670 0 0 {name=g17 lab=CP,CN pinnumber=0}
C {diglib28/sym/DIFF_BFR3.sym} 1450 620 0 0 {name=BFR spiceprefix=X}
C {cstmdig28/sym/L_DIFF.sym} 730 620 0 0 {name=L0 spiceprefix=X}
C {cstmdig28/sym/L_DIFF.sym} 1110 620 0 0 {name=L1 spiceprefix=X}
