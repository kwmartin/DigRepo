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
N 480 730 500 730 {lab=QP,QN}
C {custom_devs/lab1_pin.sym} 480 730 0 0 {name=g3 lab=QP,QN pinnumber=1}
N 500 700 520 700 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 520 700 0 1 {name=g4 lab=CP,CN pinnumber=1}
N 500 670 520 670 {lab=R}
C {custom_devs/lab1_pin.sym} 520 670 0 1 {name=g5 lab=R pinnumber=1}
N 1470 670 1480 670 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1470 670 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1260 650 1480 650 {lab=L1P,L1N}
C {custom_devs/lab1_wire.sym} 1370 650 0 0 {name=g7 lab=L1P,L1N pinnumber=1}
N 1540 650 1560 650 {lab=QP,QN}
C {custom_devs/lab1_pin.sym} 1560 650 0 1 {name=g8 lab=QP,QN pinnumber=1}
N 720 710 730 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 720 710 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
N 710 650 730 650 {lab=DP,DN}
C {custom_devs/lab1_pin.sym} 710 650 0 0 {name=g10 lab=DP,DN pinnumber=1}
N 710 670 730 670 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 710 670 0 0 {name=g11 lab=CP,CN pinnumber=1}
N 710 690 730 690 {lab=R,RN}
C {custom_devs/lab1_pin.sym} 710 690 0 0 {name=g12 lab=R,RN pinnumber=1}
N 1120 670 1140 670 {lab=CN,CP}
C {custom_devs/lab1_pin.sym} 1120 670 0 0 {name=g13 lab=CN,CP pinnumber=1}
N 1130 710 1140 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1130 710 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
N 850 650 1140 650 {lab=L0P,L0N}
C {custom_devs/lab1_wire.sym} 995 650 0 0 {name=g15 lab=L0P,L0N pinnumber=1}
N 1120 690 1140 690 {lab=R,RN}
C {custom_devs/lab1_pin.sym} 1120 690 0 0 {name=g16 lab=R,RN pinnumber=1}
N 950 850 960 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 950 850 0 0 {name=g17 lab=VDD,VSS pinnumber=1}
N 940 830 960 830 {lab=R}
C {custom_devs/lab1_pin.sym} 940 830 0 0 {name=g18 lab=R pinnumber=1}
N 1020 830 1040 830 {lab=RN}
C {custom_devs/lab1_pin.sym} 1040 830 0 1 {name=g19 lab=RN pinnumber=1}
C {devices/title.sym} 570 530 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 500 610 0 0 {name=g20 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 500 640 0 0 {name=g21 lab=DP,DN pinnumber=0}
C {devices/opin.sym} 500 730 0 0 {name=g22 lab=QP,QN pinnumber=1}
C {devices/ipin.sym} 500 700 0 0 {name=g23 lab=CP,CN pinnumber=0}
C {devices/ipin.sym} 500 670 0 0 {name=g24 lab=R pinnumber=0}
C {diglib28/sym/DIFF_BFR3.sym} 1480 620 0 0 {name=BFR spiceprefix=X}
C {cstmdig28/sym/LR_DIFF.sym} 730 620 0 0 {name=L0 spiceprefix=X}
C {cstmdig28/sym/LR_DIFF.sym} 1140 620 0 0 {name=L1 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 960 800 0 0 {name=INV spiceprefix=X}
