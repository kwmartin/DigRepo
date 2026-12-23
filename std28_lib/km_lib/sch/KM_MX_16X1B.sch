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
N 470 530 490 530 {lab=VDD,VSS}
N 450 620 470 620 {lab=OUT}
N 470 560 490 560 {lab=S[3:0]}
N 470 590 490 590 {lab=D[15:0]}
N 940 720 960 720 {lab=DA[3]}
N 750 760 760 760 {lab=VDD,VSS}
N 740 740 760 740 {lab=D[15:12]}
N 740 720 760 720 {lab=SA_[3:0]}
N 690 570 700 570 {lab=VDD,VSS}
N 680 550 700 550 {lab=S[1:0]}
N 820 550 840 550 {lab=SA_[3:0]}
N 1250 550 1270 550 {lab=SB_[3:0]}
N 1110 550 1130 550 {lab=S[3:2]}
N 1120 570 1130 570 {lab=VDD,VSS}
N 740 830 760 830 {lab=SA_[3:0]}
N 750 870 760 870 {lab=VDD,VSS}
N 740 850 760 850 {lab=D[11:8]}
N 940 830 960 830 {lab=DA[2]}
N 940 940 960 940 {lab=DA[1]}
N 740 960 760 960 {lab=D[7:4]}
N 750 980 760 980 {lab=VDD,VSS}
N 740 940 760 940 {lab=SA_[3:0]}
N 940 1040 960 1040 {lab=DA[0]}
N 740 1060 760 1060 {lab=D[3:0]}
N 750 1080 760 1080 {lab=VDD,VSS}
N 740 1040 760 1040 {lab=SA_[3:0]}
N 1350 700 1370 700 {lab=OUT}
N 1150 720 1170 720 {lab=DA[3:0]}
N 1160 740 1170 740 {lab=VDD,VSS}
N 1150 700 1170 700 {lab=SB_[3:0]}
C {custom_devs/lab_pin2.sym} 490 530 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 450 620 0 0 {name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 560 0 1 {name=g3 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 590 0 1 {name=g4 lab=D[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 720 0 1 {name=g5 lab=DA[3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 760 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 740 0 0 {name=g7 lab=D[15:12] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 720 0 0 {name=g8 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 570 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 550 0 0 {name=g10 lab=S[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 550 0 1 {name=g11 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1270 550 0 1 {name=g12 lab=SB_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 550 0 0 {name=g13 lab=S[3:2] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1120 570 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 830 0 0 {name=g15 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 870 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 850 0 0 {name=g17 lab=D[11:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 830 0 1 {name=g18 lab=DA[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 940 0 1 {name=g19 lab=DA[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 960 0 0 {name=g20 lab=D[7:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 980 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 940 0 0 {name=g22 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 1040 0 1 {name=g23 lab=DA[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 1060 0 0 {name=g24 lab=D[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 1080 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 1040 0 0 {name=g26 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1370 700 0 1 {name=g27 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 720 0 0 {name=g28 lab=DA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1160 740 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1150 700 0 0 {name=g30 lab=SB_[3:0] pinnumber=1}
C {custom_devs/title.sym} 540 450 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 470 620 0 0 {name=g31 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 470 530 0 0 {name=g32 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 470 560 0 0 {name=g33 lab=S[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 470 590 0 0 {name=g34 lab=D[15:0] pinnumber=0}
C {km_lib/sym/KM_MX_4X1.sym} 760 690 0 0 {name=MX3 spiceprefix=X}
C {km_lib/sym/KM_DEC_2X4.sym} 700 520 0 0 {name=DECA spiceprefix=X}
C {km_lib/sym/KM_DEC_2X4.sym} 1130 520 0 0 {name=DECB spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 800 0 0 {name=MX2 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 910 0 0 {name=MX1 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 760 1010 0 0 {name=MX0 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 1170 670 0 0 {name=MX_OUT spiceprefix=X}
