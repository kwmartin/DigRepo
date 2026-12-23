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
N 600 710 620 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 620 710 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 580 770 600 770 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 580 770 0 0 {name=g2 lab=OUT[15:0] pinnumber=1}
N 600 740 620 740 {lab=IN[15:0]}
C {custom_devs/lab1_pin.sym} 620 740 0 1 {name=g3 lab=IN[15:0] pinnumber=1}
N 1020 810 1030 810 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1020 810 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 1010 750 1030 750 {lab=VSS,VSS,VSS,VSS,IN[15:4]}
C {custom_devs/lab_pin2.sym} 1010 750 0 0 {name=g5 lab=VSS,VSS,VSS,VSS,IN[15:4] pinnumber=1}
N 1010 770 1030 770 {lab=VSS,VSS,VSS,IN[15:3]}
C {custom_devs/lab_pin2.sym} 1010 770 0 0 {name=g6 lab=VSS,VSS,VSS,IN[15:3] pinnumber=1}
N 1010 730 1030 730 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1010 730 0 0 {name=g7 lab=VSS pinnumber=1}
N 1170 750 1190 750 {lab=P}
C {custom_devs/lab1_pin.sym} 1190 750 0 1 {name=g8 lab=P pinnumber=1}
N 1170 730 1190 730 {lab=G}
C {custom_devs/lab1_pin.sym} 1190 730 0 1 {name=g9 lab=G pinnumber=1}
N 1170 770 1190 770 {lab=OUT[15:0]}
C {custom_devs/lab1_pin.sym} 1190 770 0 1 {name=g10 lab=OUT[15:0] pinnumber=1}
N 1170 790 1190 790 {lab=CO}
C {custom_devs/lab1_pin.sym} 1190 790 0 1 {name=g11 lab=CO pinnumber=1}
C {custom_devs/title.sym} 640 630 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 600 710 0 0 {name=g12 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 600 770 0 0 {name=g13 lab=OUT[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 600 740 0 0 {name=g14 lab=IN[15:0] pinnumber=0}
C {km_lib/sym/CLA16.sym} 1030 700 0 0 {name=ADDR1R spiceprefix=X}
