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
N 170 580 190 580 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 190 580 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 170 610 190 610 {lab=IN[9:0]}
C {custom_devs/lab1_pin.sym} 190 610 0 1 {name=g2 lab=IN[9:0] pinnumber=1}
N 150 640 170 640 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 150 640 0 0 {name=g3 lab=OUT[9:0] pinnumber=1}
N 740 680 750 680 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 680 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 730 620 750 620 {lab=VSS,IN[9:1]}
C {custom_devs/lab_pin2.sym} 730 620 0 0 {name=g5 lab=VSS,IN[9:1] pinnumber=1}
N 730 640 750 640 {lab=VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,IN[9:8]}
C {custom_devs/lab_pin2.sym} 730 640 0 0 {name=g6 lab=VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,IN[9:8] pinnumber=1}
N 730 600 750 600 {lab=VSS}
C {custom_devs/lab_pin2.sym} 730 600 0 0 {name=g7 lab=VSS pinnumber=1}
N 870 620 890 620 {lab=P1}
C {custom_devs/lab1_pin.sym} 890 620 0 1 {name=g8 lab=P1 pinnumber=1}
N 870 600 890 600 {lab=G1}
C {custom_devs/lab1_pin.sym} 890 600 0 1 {name=g9 lab=G1 pinnumber=1}
N 870 640 890 640 {lab=S1_[9:0]}
C {custom_devs/lab1_pin.sym} 890 640 0 1 {name=g10 lab=S1_[9:0] pinnumber=1}
N 870 660 890 660 {lab=CO1}
C {custom_devs/lab1_pin.sym} 890 660 0 1 {name=g11 lab=CO1 pinnumber=1}
N 870 800 890 800 {lab=S2_[9:0]}
C {custom_devs/lab1_pin.sym} 890 800 0 1 {name=g12 lab=S2_[9:0] pinnumber=1}
N 730 760 750 760 {lab=VSS}
C {custom_devs/lab_pin2.sym} 730 760 0 0 {name=g13 lab=VSS pinnumber=1}
N 730 780 750 780 {lab=VSS,VSS,IN[9:2]}
C {custom_devs/lab_pin2.sym} 730 780 0 0 {name=g14 lab=VSS,VSS,IN[9:2] pinnumber=1}
N 730 800 750 800 {lab=VSS,VSS,VSS,VSS,VSS,IN[9:5]}
C {custom_devs/lab_pin2.sym} 730 800 0 0 {name=g15 lab=VSS,VSS,VSS,VSS,VSS,IN[9:5] pinnumber=1}
N 870 820 890 820 {lab=CO2}
C {custom_devs/lab1_pin.sym} 890 820 0 1 {name=g16 lab=CO2 pinnumber=1}
N 870 760 890 760 {lab=G2}
C {custom_devs/lab1_pin.sym} 890 760 0 1 {name=g17 lab=G2 pinnumber=1}
N 870 780 890 780 {lab=P2}
C {custom_devs/lab1_pin.sym} 890 780 0 1 {name=g18 lab=P2 pinnumber=1}
N 740 840 750 840 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 840 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
N 1250 640 1270 640 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 1270 640 0 1 {name=g20 lab=OUT[9:0] pinnumber=1}
N 1110 600 1130 600 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1110 600 0 0 {name=g21 lab=VSS pinnumber=1}
N 1110 620 1130 620 {lab=S1_[9:0]}
C {custom_devs/lab1_pin.sym} 1110 620 0 0 {name=g22 lab=S1_[9:0] pinnumber=1}
N 1110 640 1130 640 {lab=S2_[9:0]}
C {custom_devs/lab1_pin.sym} 1110 640 0 0 {name=g23 lab=S2_[9:0] pinnumber=1}
N 1250 660 1270 660 {lab=CO3}
C {custom_devs/lab1_pin.sym} 1270 660 0 1 {name=g24 lab=CO3 pinnumber=1}
N 1250 600 1270 600 {lab=G3}
C {custom_devs/lab1_pin.sym} 1270 600 0 1 {name=g25 lab=G3 pinnumber=1}
N 1250 620 1270 620 {lab=P3}
C {custom_devs/lab1_pin.sym} 1270 620 0 1 {name=g26 lab=P3 pinnumber=1}
N 1120 680 1130 680 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1120 680 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 220 500 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 170 580 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 170 610 0 0 {name=g29 lab=IN[9:0] pinnumber=0}
C {custom_devs/opin.sym} 170 640 0 0 {name=g30 lab=OUT[9:0] pinnumber=1}
C {km_lib/sym/CLA10.sym} 750 570 0 0 {name=ADDR1 spiceprefix=X}
C {km_lib/sym/CLA10.sym} 750 730 0 0 {name=ADDR2 spiceprefix=X}
C {km_lib/sym/CLA10.sym} 1130 570 0 0 {name=ADDR3 spiceprefix=X}
