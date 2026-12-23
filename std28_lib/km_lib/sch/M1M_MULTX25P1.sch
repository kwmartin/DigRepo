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
N 150 580 170 580 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 170 580 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 150 610 170 610 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 170 610 0 1 {name=g2 lab=IN[15:0] pinnumber=1}
N 130 640 150 640 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 130 640 0 0 {name=g3 lab=OUT[15:0] pinnumber=1}
N 740 680 750 680 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 680 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 730 620 750 620 {lab=VSS,IN[15:1]}
C {custom_devs/lab_pin2.sym} 730 620 0 0 {name=g5 lab=VSS,IN[15:1] pinnumber=1}
N 730 640 750 640 {lab=VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,IN[15:8]}
C {custom_devs/lab_pin2.sym} 730 640 0 0 {name=g6 lab=VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,IN[15:8] pinnumber=1}
N 730 600 750 600 {lab=VSS}
C {custom_devs/lab_pin2.sym} 730 600 0 0 {name=g7 lab=VSS pinnumber=1}
N 890 620 910 620 {lab=P1}
C {custom_devs/lab1_pin.sym} 910 620 0 1 {name=g8 lab=P1 pinnumber=1}
N 890 600 910 600 {lab=G1}
C {custom_devs/lab1_pin.sym} 910 600 0 1 {name=g9 lab=G1 pinnumber=1}
N 890 640 910 640 {lab=S1_[15:0]}
C {custom_devs/lab1_pin.sym} 910 640 0 1 {name=g10 lab=S1_[15:0] pinnumber=1}
N 890 660 910 660 {lab=CO1}
C {custom_devs/lab1_pin.sym} 910 660 0 1 {name=g11 lab=CO1 pinnumber=1}
N 890 800 910 800 {lab=S2_[15:0]}
C {custom_devs/lab1_pin.sym} 910 800 0 1 {name=g12 lab=S2_[15:0] pinnumber=1}
N 730 760 750 760 {lab=VSS}
C {custom_devs/lab_pin2.sym} 730 760 0 0 {name=g13 lab=VSS pinnumber=1}
N 730 780 750 780 {lab=VSS,VSS,IN[15:2]}
C {custom_devs/lab_pin2.sym} 730 780 0 0 {name=g14 lab=VSS,VSS,IN[15:2] pinnumber=1}
N 730 800 750 800 {lab=VSS,VSS,VSS,VSS,VSS,IN[15:5]}
C {custom_devs/lab_pin2.sym} 730 800 0 0 {name=g15 lab=VSS,VSS,VSS,VSS,VSS,IN[15:5] pinnumber=1}
N 890 820 910 820 {lab=CO2}
C {custom_devs/lab1_pin.sym} 910 820 0 1 {name=g16 lab=CO2 pinnumber=1}
N 890 760 910 760 {lab=G2}
C {custom_devs/lab1_pin.sym} 910 760 0 1 {name=g17 lab=G2 pinnumber=1}
N 890 780 910 780 {lab=P2}
C {custom_devs/lab1_pin.sym} 910 780 0 1 {name=g18 lab=P2 pinnumber=1}
N 740 840 750 840 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 840 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
N 1320 640 1340 640 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 1340 640 0 1 {name=g20 lab=OUT[15:0] pinnumber=1}
N 1160 600 1180 600 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1160 600 0 0 {name=g21 lab=VSS pinnumber=1}
N 1160 620 1180 620 {lab=S1_[15:0]}
C {custom_devs/lab1_pin.sym} 1160 620 0 0 {name=g22 lab=S1_[15:0] pinnumber=1}
N 1160 640 1180 640 {lab=S2_[15:0]}
C {custom_devs/lab1_pin.sym} 1160 640 0 0 {name=g23 lab=S2_[15:0] pinnumber=1}
N 1320 660 1340 660 {lab=CO3}
C {custom_devs/lab1_pin.sym} 1340 660 0 1 {name=g24 lab=CO3 pinnumber=1}
N 1320 600 1340 600 {lab=G3}
C {custom_devs/lab1_pin.sym} 1340 600 0 1 {name=g25 lab=G3 pinnumber=1}
N 1320 620 1340 620 {lab=P3}
C {custom_devs/lab1_pin.sym} 1340 620 0 1 {name=g26 lab=P3 pinnumber=1}
N 1170 680 1180 680 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1170 680 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 190 500 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 150 580 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 150 610 0 0 {name=g29 lab=IN[15:0] pinnumber=0}
C {custom_devs/opin.sym} 150 640 0 0 {name=g30 lab=OUT[15:0] pinnumber=1}
C {km_lib/sym/CLA16.sym} 750 570 0 0 {name=ADDR1 spiceprefix=X}
C {km_lib/sym/CLA16.sym} 750 730 0 0 {name=ADDR2 spiceprefix=X}
C {km_lib/sym/CLA16.sym} 1180 570 0 0 {name=ADDR3 spiceprefix=X}
