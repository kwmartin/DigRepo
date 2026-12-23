v {xschem version=2.9.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
S {}
V {}
E {}
N 230 90 250 90 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 250 90 0 1 {{name=g1 lab=VDD,VSS pinnumber=1}}
N 1920 100 1940 100 {lab=OUT[5:0]}
C {custom_devs/lab1_pin.sym} 1920 100 0 0 {{name=g2 lab=OUT[5:0] pinnumber=1}}
N 230 120 250 120 {lab=IN[5:0]}
C {custom_devs/lab1_pin.sym} 250 120 0 1 {{name=g3 lab=IN[5:0] pinnumber=1}}
N 1020 650 1030 650 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1020 650 0 0 {{name=g4 lab=VDD,VSS pinnumber=1}}
N 1090 630 1110 630 {lab=OUT[5:4]}
C {custom_devs/lab1_pin.sym} 1110 630 0 1 {{name=g5 lab=OUT[5:4] pinnumber=1}}
N 1180 800 1200 800 {lab=P}
C {custom_devs/lab1_pin.sym} 1200 800 0 1 {{name=g6 lab=P pinnumber=1}}
N 1180 780 1200 780 {lab=G}
C {custom_devs/lab1_pin.sym} 1200 780 0 1 {{name=g7 lab=G pinnumber=1}}
N 1180 820 1200 820 {lab=OUT[5:0]}
C {custom_devs/lab1_pin.sym} 1200 820 0 1 {{name=g8 lab=OUT[5:0] pinnumber=1}}
N 1180 840 1200 840 {lab=CO}
C {custom_devs/lab1_pin.sym} 1200 840 0 1 {{name=g9 lab=CO pinnumber=1}}
N 980 780 1000 780 {lab=VSS}
C {custom_devs/lab_pin2.sym} 980 780 0 0 {{name=g10 lab=VSS pinnumber=1}}
N 990 860 1000 860 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 990 860 0 0 {{name=g11 lab=VDD,VSS pinnumber=1}}
N 980 820 1000 820 {lab=VSS,VSS,IN[5:2]}
C {custom_devs/lab_pin2.sym} 980 820 0 0 {{name=g12 lab=VSS,VSS,IN[5:2] pinnumber=1}}
N 980 800 1000 800 {lab=VSS,VSS,VSS,VSS,IN[5:4]}
C {custom_devs/lab_pin2.sym} 980 800 0 0 {{name=g13 lab=VSS,VSS,VSS,VSS,IN[5:4] pinnumber=1}}
C {custom_devs/title.sym} 700 100 0 0 {{name=l1 author="Kenneth Martin"}
C {diglib28/sym/TI_LO.sym} 1030 600 0 0 {name=TILO[0:1]1}
C {custom_devs/ipin.sym} 230 90 0 0 {{name=g14 lab=VDD,VSS pinnumber=0}}
C {custom_devs/opin.sym} 1940 100 0 0 {{name=g15 lab=OUT[5:0] pinnumber=1}}
C {custom_devs/ipin.sym} 230 120 0 0 {{name=g16 lab=IN[5:0] pinnumber=0}}
C {km_lib/sym/CLA6.sym} 1000 750 0 0 {name=ADDR1R}
N 1180 840 1120 840 {lab=CO}
N 1180 780 1120 780 {lab=G}
N 1180 800 1120 800 {lab=P}
N 1180 820 1120 820 {lab=OUT[5:0]}
