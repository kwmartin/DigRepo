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
N 480 630 500 630 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 500 630 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 480 660 500 660 {lab=DP,DN}
C {custom_devs/lab1_pin.sym} 500 660 0 1 {name=g2 lab=DP,DN pinnumber=1}
N 460 750 480 750 {lab=QP,QN}
C {custom_devs/lab1_pin.sym} 460 750 0 0 {name=g3 lab=QP,QN pinnumber=1}
N 480 720 500 720 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 500 720 0 1 {name=g4 lab=CP,CN pinnumber=1}
N 690 670 710 670 {lab=DP,DN}
C {custom_devs/lab1_pin.sym} 690 670 0 0 {name=g5 lab=DP,DN pinnumber=1}
N 830 670 1060 670 {lab=L0P,L0N}
C {custom_devs/lab1_wire.sym} 945 670 0 0 {name=g6 lab=L0P,L0N pinnumber=1}
N 1050 730 1060 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1050 730 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 1040 690 1060 690 {lab=CN,CP}
C {custom_devs/lab1_pin.sym} 1040 690 0 0 {name=g8 lab=CN,CP pinnumber=1}
N 690 690 710 690 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 690 690 0 0 {name=g9 lab=CP,CN pinnumber=1}
N 700 730 710 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 700 730 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 1180 670 1200 670 {lab=L1P,L1N}
C {custom_devs/lab1_pin.sym} 1200 670 0 1 {name=g11 lab=L1P,L1N pinnumber=1}
N 690 710 710 710 {lab=R,RN}
C {custom_devs/lab1_pin.sym} 690 710 0 0 {name=g12 lab=R,RN pinnumber=1}
N 1040 710 1060 710 {lab=R,RN}
C {custom_devs/lab1_pin.sym} 1040 710 0 0 {name=g13 lab=R,RN pinnumber=1}
N 480 690 500 690 {lab=R}
C {custom_devs/lab1_pin.sym} 500 690 0 1 {name=g14 lab=R pinnumber=1}
N 980 870 990 870 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 980 870 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 970 850 990 850 {lab=R}
C {custom_devs/lab1_pin.sym} 970 850 0 0 {name=g16 lab=R pinnumber=1}
N 1050 850 1070 850 {lab=RN}
C {custom_devs/lab1_pin.sym} 1070 850 0 1 {name=g17 lab=RN pinnumber=1}
N 1490 690 1510 690 {lab=QN}
C {custom_devs/lab1_pin.sym} 1510 690 0 1 {name=g18 lab=QN pinnumber=1}
N 1390 670 1410 670 {lab=L1P}
C {custom_devs/lab1_pin.sym} 1390 670 0 0 {name=g19 lab=L1P pinnumber=1}
N 1490 670 1510 670 {lab=QP}
C {custom_devs/lab1_pin.sym} 1510 670 0 1 {name=g20 lab=QP pinnumber=1}
N 1390 690 1410 690 {lab=L1N}
C {custom_devs/lab1_pin.sym} 1390 690 0 0 {name=g21 lab=L1N pinnumber=1}
N 1400 710 1410 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1400 710 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {devices/title.sym} 550 550 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 480 630 0 0 {name=g23 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 480 660 0 0 {name=g24 lab=DP,DN pinnumber=0}
C {devices/opin.sym} 480 750 0 0 {name=g25 lab=QP,QN pinnumber=1}
C {devices/ipin.sym} 480 720 0 0 {name=g26 lab=CP,CN pinnumber=0}
C {devices/ipin.sym} 480 690 0 0 {name=g27 lab=R pinnumber=0}
C {cstmdig28/sym/LR_DIFF.sym} 1060 640 0 0 {name=L1 spiceprefix=X}
C {cstmdig28/sym/LR_DIFF.sym} 710 640 0 0 {name=L0 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 990 820 0 0 {name=INV spiceprefix=X}
C {diglib28/sym/DIFF_BFR3A.sym} 1410 640 0 0 {name=BFR spiceprefix=X}
