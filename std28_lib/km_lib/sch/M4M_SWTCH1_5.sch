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
N 700 540 720 540 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 720 540 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 680 600 700 600 {lab=OUT[5:0]}
C {custom_devs/lab1_pin.sym} 680 600 0 0 {name=g2 lab=OUT[5:0] pinnumber=1}
N 700 570 720 570 {lab=IN[5:0]}
C {custom_devs/lab1_pin.sym} 720 570 0 1 {name=g3 lab=IN[5:0] pinnumber=1}
N 1020 780 1030 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1020 780 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 1010 720 1030 720 {lab=VSS,VSS,IN[5:4]}
C {custom_devs/lab_pin2.sym} 1010 720 0 0 {name=g5 lab=VSS,VSS,IN[5:4] pinnumber=1}
N 1010 740 1030 740 {lab=VSS,IN[5:3]}
C {custom_devs/lab_pin2.sym} 1010 740 0 0 {name=g6 lab=VSS,IN[5:3] pinnumber=1}
N 1010 700 1030 700 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1010 700 0 0 {name=g7 lab=VSS pinnumber=1}
N 1150 720 1170 720 {lab=P}
C {custom_devs/lab1_pin.sym} 1170 720 0 1 {name=g8 lab=P pinnumber=1}
N 1150 700 1170 700 {lab=G}
C {custom_devs/lab1_pin.sym} 1170 700 0 1 {name=g9 lab=G pinnumber=1}
N 1150 740 1170 740 {lab=OUT[3:0]}
C {custom_devs/lab1_pin.sym} 1170 740 0 1 {name=g10 lab=OUT[3:0] pinnumber=1}
N 1150 760 1170 760 {lab=CO}
C {custom_devs/lab1_pin.sym} 1170 760 0 1 {name=g11 lab=CO pinnumber=1}
N 1050 600 1060 600 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1050 600 0 0 {name=g12 lab=VDD,VSS pinnumber=1}
N 1120 580 1140 580 {lab=OUT[5:4]}
C {custom_devs/lab1_pin.sym} 1140 580 0 1 {name=g13 lab=OUT[5:4] pinnumber=1}
C {custom_devs/title.sym} 750 460 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 700 540 0 0 {name=g14 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 700 600 0 0 {name=g15 lab=OUT[5:0] pinnumber=1}
C {custom_devs/ipin.sym} 700 570 0 0 {name=g16 lab=IN[5:0] pinnumber=0}
C {km_lib/sym/CLA4.sym} 1030 670 0 0 {name=ADDR1R spiceprefix=X}
C {diglib28/sym/TI_LO.sym} 1060 550 0 0 {name=TILO[5:4] spiceprefix=X}
