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
N 520 730 540 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 540 730 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 520 760 540 760 {lab=DP,DN}
C {custom_devs/lab1_pin.sym} 540 760 0 1 {name=g2 lab=DP,DN pinnumber=1}
N 500 850 520 850 {lab=QP,QN}
C {custom_devs/lab1_pin.sym} 500 850 0 0 {name=g3 lab=QP,QN pinnumber=1}
N 520 820 540 820 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 540 820 0 1 {name=g4 lab=CP,CN pinnumber=1}
N 1010 790 1030 790 {lab=CN,CP}
C {custom_devs/lab1_pin.sym} 1010 790 0 0 {name=g5 lab=CN,CP pinnumber=1}
N 1020 830 1030 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1020 830 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 1010 810 1030 810 {lab=RP,RN}
C {custom_devs/lab1_pin.sym} 1010 810 0 0 {name=g7 lab=RP,RN pinnumber=1}
N 730 810 750 810 {lab=RP,RN}
C {custom_devs/lab1_pin.sym} 730 810 0 0 {name=g8 lab=RP,RN pinnumber=1}
N 730 770 750 770 {lab=DP,DN}
C {custom_devs/lab1_pin.sym} 730 770 0 0 {name=g9 lab=DP,DN pinnumber=1}
N 740 830 750 830 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 830 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 730 790 750 790 {lab=CP,CN}
C {custom_devs/lab1_pin.sym} 730 790 0 0 {name=g11 lab=CP,CN pinnumber=1}
N 870 770 1030 770 {lab=L0P,L0N}
C {custom_devs/lab1_wire.sym} 950 770 0 0 {name=g12 lab=L0P,L0N pinnumber=1}
N 1150 770 1170 770 {lab=L1P,L1N}
C {custom_devs/lab1_pin.sym} 1170 770 0 1 {name=g13 lab=L1P,L1N pinnumber=1}
N 520 790 540 790 {lab=RP,RN}
C {custom_devs/lab1_pin.sym} 540 790 0 1 {name=g14 lab=RP,RN pinnumber=1}
N 1370 810 1380 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1370 810 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 1360 770 1380 770 {lab=L1P}
C {custom_devs/lab1_pin.sym} 1360 770 0 0 {name=g16 lab=L1P pinnumber=1}
N 1360 790 1380 790 {lab=L1N}
C {custom_devs/lab1_pin.sym} 1360 790 0 0 {name=g17 lab=L1N pinnumber=1}
N 1460 770 1480 770 {lab=QP}
C {custom_devs/lab1_pin.sym} 1480 770 0 1 {name=g18 lab=QP pinnumber=1}
N 1460 790 1480 790 {lab=QN}
C {custom_devs/lab1_pin.sym} 1480 790 0 1 {name=g19 lab=QN pinnumber=1}
C {devices/title.sym} 590 650 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 520 730 0 0 {name=g20 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 520 760 0 0 {name=g21 lab=DP,DN pinnumber=0}
C {devices/opin.sym} 520 850 0 0 {name=g22 lab=QP,QN pinnumber=1}
C {devices/ipin.sym} 520 820 0 0 {name=g23 lab=CP,CN pinnumber=0}
C {cstmdig28/sym/LR_DIFF.sym} 750 740 0 0 {name=L0 spiceprefix=X}
C {cstmdig28/sym/LR_DIFF.sym} 1030 740 0 0 {name=L1 spiceprefix=X}
C {devices/ipin.sym} 520 790 0 0 {name=g24 lab=RP,RN pinnumber=0}
C {diglib28/sym/DIFF_BFR3A.sym} 1380 740 0 0 {name=BFR spiceprefix=X}
