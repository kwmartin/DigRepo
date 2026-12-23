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
N 490 660 510 660 {lab=OUT}
N 510 630 530 630 {lab=D[15:0]}
N 880 590 900 590 {lab=MXO[3]}
N 740 610 760 610 {lab=D[15:12]}
N 740 590 760 590 {lab=S[1:0]}
N 750 630 760 630 {lab=VDD,VSS}
N 880 710 900 710 {lab=MXO[2]}
N 740 730 760 730 {lab=D[11:8]}
N 740 710 760 710 {lab=S[1:0]}
N 750 750 760 750 {lab=VDD,VSS}
N 750 870 760 870 {lab=VDD,VSS}
N 740 830 760 830 {lab=S[1:0]}
N 740 850 760 850 {lab=D[7:4]}
N 880 830 900 830 {lab=MXO[1]}
N 880 950 900 950 {lab=MXO[0]}
N 740 970 760 970 {lab=D[3:0]}
N 740 950 760 950 {lab=S[1:0]}
N 750 990 760 990 {lab=VDD,VSS}
N 1220 950 1240 950 {lab=OUT}
N 1080 970 1100 970 {lab=MXO[3:0]}
N 1080 950 1100 950 {lab=S[3:2]}
N 1090 990 1100 990 {lab=VDD,VSS}
N 510 600 530 600 {lab=S[3:0]}
N 510 570 530 570 {lab=VDD,VSS}
C {custom_devs/lab1_pin.sym} 490 660 0 0 {name=g1 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 630 0 1 {name=g2 lab=D[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 590 0 1 {name=g3 lab=MXO[3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 610 0 0 {name=g4 lab=D[15:12] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 590 0 0 {name=g5 lab=S[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 630 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 710 0 1 {name=g7 lab=MXO[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 730 0 0 {name=g8 lab=D[11:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 710 0 0 {name=g9 lab=S[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 750 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 870 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 830 0 0 {name=g12 lab=S[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 850 0 0 {name=g13 lab=D[7:4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 830 0 1 {name=g14 lab=MXO[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 950 0 1 {name=g15 lab=MXO[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 970 0 0 {name=g16 lab=D[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 950 0 0 {name=g17 lab=S[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 990 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1240 950 0 1 {name=g19 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 970 0 0 {name=g20 lab=MXO[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 950 0 0 {name=g21 lab=S[3:2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 990 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 600 0 1 {name=g23 lab=S[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 570 0 1 {name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 580 490 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 510 660 0 0 {name=g25 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 510 630 0 0 {name=g26 lab=D[15:0] pinnumber=0}
C {km_lib/sym/KM_4TO1_MX.sym} 760 560 0 0 {name=MX3 spiceprefix=X}
C {km_lib/sym/KM_4TO1_MX.sym} 760 680 0 0 {name=MX2 spiceprefix=X}
C {km_lib/sym/KM_4TO1_MX.sym} 760 800 0 0 {name=MX1 spiceprefix=X}
C {km_lib/sym/KM_4TO1_MX.sym} 760 920 0 0 {name=MX0 spiceprefix=X}
C {km_lib/sym/KM_4TO1_MX.sym} 1100 920 0 0 {name=MX4 spiceprefix=X}
C {custom_devs/ipin.sym} 510 600 0 0 {name=g27 lab=S[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 510 570 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
