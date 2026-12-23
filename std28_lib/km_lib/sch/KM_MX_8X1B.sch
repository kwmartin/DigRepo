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
N 470 560 490 560 {lab=S[2:0]}
N 470 590 490 590 {lab=D[7:0]}
N 690 570 700 570 {lab=VDD,VSS}
N 680 550 700 550 {lab=S[1:0]}
N 820 550 840 550 {lab=SA_[3:0]}
N 850 650 870 650 {lab=DA[1]}
N 650 670 670 670 {lab=D[7:4]}
N 660 690 670 690 {lab=VDD,VSS}
N 650 650 670 650 {lab=SA_[3:0]}
N 850 750 870 750 {lab=DA[0]}
N 650 770 670 770 {lab=D[3:0]}
N 660 790 670 790 {lab=VDD,VSS}
N 650 750 670 750 {lab=SA_[3:0]}
N 1330 790 1350 790 {lab=OUT}
N 1130 810 1150 810 {lab=DA[1:0]}
N 1140 830 1150 830 {lab=VDD,VSS}
N 1130 790 1150 790 {lab=SB_[1:0]}
N 1190 580 1200 580 {lab=VDD,VSS}
N 1180 560 1200 560 {lab=S[2]}
N 1260 560 1280 560 {lab=SB_[0]}
N 1190 670 1200 670 {lab=VDD,VSS}
N 1180 650 1200 650 {lab=S[2]}
N 1260 650 1280 650 {lab=SB_[1]}
C {custom_devs/lab_pin2.sym} 490 530 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 450 620 0 0 {name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 560 0 1 {name=g3 lab=S[2:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 490 590 0 1 {name=g4 lab=D[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 570 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 550 0 0 {name=g10 lab=S[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 550 0 1 {name=g11 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 650 0 1 {name=g19 lab=DA[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 670 0 0 {name=g20 lab=D[7:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 660 690 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 650 0 0 {name=g22 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 750 0 1 {name=g23 lab=DA[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 770 0 0 {name=g24 lab=D[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 660 790 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 750 0 0 {name=g26 lab=SA_[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1350 790 0 1 {name=g27 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 810 0 0 {name=g28 lab=DA[1:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1140 830 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 790 0 0 {name=g30 lab=SB_[1:0] pinnumber=1}
C {custom_devs/title.sym} 540 450 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 470 620 0 0 {name=g31 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 470 530 0 0 {name=g32 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 470 560 0 0 {name=g33 lab=S[2:0] pinnumber=0}
C {custom_devs/ipin.sym} 470 590 0 0 {name=g34 lab=D[7:0] pinnumber=0}
C {km_lib/sym/KM_DEC_2X4.sym} 700 520 0 0 {name=DECA spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 670 620 0 0 {name=MX1 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 670 720 0 0 {name=MX0 spiceprefix=X}
C {km_lib/sym/KM_MX_2X1.sym} 1150 760 0 0 {name=MX_OUT1 spiceprefix=X circuit=async}
C {diglib28/sym/INV2_1X1.sym} 1200 530 0 0 {name=X1 spiceprefix=X circuit=async}
C {custom_devs/lab_pin2.sym} 1190 580 0 0 {name=g35 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1180 560 0 0 {name=g36 lab=S[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1280 560 0 1 {name=g37 lab=SB_[0] pinnumber=1}
C {diglib28/sym/BUF2_1X1.sym} 1200 620 0 0 {name=X2 spiceprefix=X circuit=async}
C {custom_devs/lab_pin2.sym} 1190 670 0 0 {name=g38 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1180 650 0 0 {name=g39 lab=S[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1280 650 0 1 {name=g40 lab=SB_[1] pinnumber=1}
