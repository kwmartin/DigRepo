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
N 530 360 550 360 {lab=CLK}
C {custom_devs/lab1_pin.sym} 550 360 0 1 {name=g1 lab=CLK pinnumber=1}
N 950 290 970 290 {lab=DLY1_[3:0]}
C {custom_devs/lab1_pin.sym} 970 290 0 1 {name=g2 lab=DLY1_[3:0] pinnumber=1}
N 790 290 810 290 {lab=D[3:0]}
C {custom_devs/lab1_pin.sym} 790 290 0 0 {name=g3 lab=D[3:0] pinnumber=1}
N 800 350 810 350 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 350 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 790 330 810 330 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 330 0 0 {name=g5 lab=CLK pinnumber=1}
N 790 310 810 310 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 310 0 0 {name=g6 lab=INIT pinnumber=1}
N 950 440 970 440 {lab=DLY2_[3:0]}
C {custom_devs/lab1_pin.sym} 970 440 0 1 {name=g7 lab=DLY2_[3:0] pinnumber=1}
N 790 440 810 440 {lab=DLY1_[3:0]}
C {custom_devs/lab1_pin.sym} 790 440 0 0 {name=g8 lab=DLY1_[3:0] pinnumber=1}
N 800 500 810 500 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 500 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
N 790 480 810 480 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 480 0 0 {name=g10 lab=CLK pinnumber=1}
N 790 460 810 460 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 460 0 0 {name=g11 lab=INIT pinnumber=1}
N 950 580 970 580 {lab=DLY3_[3:0]}
C {custom_devs/lab1_pin.sym} 970 580 0 1 {name=g12 lab=DLY3_[3:0] pinnumber=1}
N 790 580 810 580 {lab=DLY2_[3:0]}
C {custom_devs/lab1_pin.sym} 790 580 0 0 {name=g13 lab=DLY2_[3:0] pinnumber=1}
N 800 640 810 640 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 640 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
N 790 620 810 620 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 620 0 0 {name=g15 lab=CLK pinnumber=1}
N 790 600 810 600 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 600 0 0 {name=g16 lab=INIT pinnumber=1}
N 790 740 810 740 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 740 0 0 {name=g17 lab=INIT pinnumber=1}
N 790 760 810 760 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 760 0 0 {name=g18 lab=CLK pinnumber=1}
N 800 780 810 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 780 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
N 790 720 810 720 {lab=DLY3_[3:0]}
C {custom_devs/lab1_pin.sym} 790 720 0 0 {name=g20 lab=DLY3_[3:0] pinnumber=1}
N 950 720 970 720 {lab=DLY4_[3:0]}
C {custom_devs/lab1_pin.sym} 970 720 0 1 {name=g21 lab=DLY4_[3:0] pinnumber=1}
N 790 860 810 860 {lab=DLY4_[3:0]}
C {custom_devs/lab1_pin.sym} 790 860 0 0 {name=g22 lab=DLY4_[3:0] pinnumber=1}
N 800 920 810 920 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 920 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
N 790 900 810 900 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 900 0 0 {name=g24 lab=CLK pinnumber=1}
N 790 880 810 880 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 880 0 0 {name=g25 lab=INIT pinnumber=1}
N 950 860 970 860 {lab=OUT[3:0]}
C {custom_devs/lab1_pin.sym} 970 860 0 1 {name=g26 lab=OUT[3:0] pinnumber=1}
N 530 270 550 270 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 550 270 0 1 {name=g27 lab=VDD,VSS pinnumber=1}
N 530 300 550 300 {lab=D[3:0]}
C {custom_devs/lab1_pin.sym} 550 300 0 1 {name=g28 lab=D[3:0] pinnumber=1}
N 510 390 530 390 {lab=OUT[3:0]}
C {custom_devs/lab1_pin.sym} 510 390 0 0 {name=g29 lab=OUT[3:0] pinnumber=1}
N 530 330 550 330 {lab=INIT}
C {custom_devs/lab1_pin.sym} 550 330 0 1 {name=g30 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 530 360 0 0 {name=g31 lab=CLK pinnumber=0}
C {km_lib/sym/KM_RG4B.sym} 810 260 0 0 {name=REG1 spiceprefix=X}
C {km_lib/sym/KM_RG4B.sym} 810 410 0 0 {name=REG2 spiceprefix=X}
C {km_lib/sym/KM_RG4B.sym} 810 550 0 0 {name=REG3 spiceprefix=X}
C {km_lib/sym/KM_RG4B.sym} 810 690 0 0 {name=REG4 spiceprefix=X}
C {km_lib/sym/KM_RG4B.sym} 810 830 0 0 {name=REG5 spiceprefix=X}
C {custom_devs/ipin.sym} 530 270 0 0 {name=g32 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 530 300 0 0 {name=g33 lab=D[3:0] pinnumber=0}
C {custom_devs/opin.sym} 530 390 0 0 {name=g34 lab=OUT[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 530 330 0 0 {name=g35 lab=INIT pinnumber=0}
C {custom_devs/title.sym} 580 190 0 0 {name=l1 author="Kenneth Martin"}
