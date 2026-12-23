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
C {custom_devs/lab1_pin.sym} 970 290 0 1 {name=g2 lab=DLY1_[7:0] pinnumber=1}
N 790 290 810 290 {lab=D[7:0]}
C {custom_devs/lab1_pin.sym} 790 290 0 0 {name=g3 lab=D[7:0] pinnumber=1}
N 800 350 810 350 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 350 0 0 {name=g4 lab=VDD,VSS pinnumber=1}
N 790 330 810 330 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 330 0 0 {name=g5 lab=CLK pinnumber=1}
N 790 310 810 310 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 310 0 0 {name=g6 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 440 0 1 {name=g7 lab=DLY2_[7:0] pinnumber=1}
N 790 440 810 440 {lab=DLY1_[7:0]}
C {custom_devs/lab1_pin.sym} 790 440 0 0 {name=g8 lab=DLY1_[7:0] pinnumber=1}
N 800 500 810 500 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 500 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
N 790 480 810 480 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 480 0 0 {name=g10 lab=CLK pinnumber=1}
N 790 460 810 460 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 460 0 0 {name=g11 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 570 0 1 {name=g12 lab=DLY3_[7:0] pinnumber=1}
N 790 570 810 570 {lab=DLY2_[7:0]}
C {custom_devs/lab1_pin.sym} 790 570 0 0 {name=g13 lab=DLY2_[7:0] pinnumber=1}
N 800 630 810 630 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 630 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
N 790 610 810 610 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 610 0 0 {name=g15 lab=CLK pinnumber=1}
N 790 590 810 590 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 590 0 0 {name=g16 lab=INIT pinnumber=1}
N 790 720 810 720 {lab=INIT}
C {custom_devs/lab1_pin.sym} 790 720 0 0 {name=g17 lab=INIT pinnumber=1}
N 790 740 810 740 {lab=CLK}
C {custom_devs/lab1_pin.sym} 790 740 0 0 {name=g18 lab=CLK pinnumber=1}
N 800 760 810 760 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 800 760 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
N 790 700 810 700 {lab=DLY3_[7:0]}
C {custom_devs/lab1_pin.sym} 790 700 0 0 {name=g20 lab=DLY3_[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 700 0 1 {name=g21 lab=OUT[7:0] pinnumber=1}
N 530 270 550 270 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 550 270 0 1 {name=g22 lab=VDD,VSS pinnumber=1}
N 530 300 550 300 {lab=D[7:0]}
C {custom_devs/lab1_pin.sym} 550 300 0 1 {name=g23 lab=D[7:0] pinnumber=1}
N 510 390 530 390 {lab=OUT[7:0]}
C {custom_devs/lab1_pin.sym} 510 390 0 0 {name=g24 lab=OUT[7:0] pinnumber=1}
N 530 330 550 330 {lab=INIT}
C {custom_devs/lab1_pin.sym} 550 330 0 1 {name=g25 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 530 360 0 0 {name=g26 lab=CLK pinnumber=0}
C {km_lib/sym/KM_RG8B.sym} 810 260 0 0 {name=REG1 spiceprefix=X}
C {km_lib/sym/KM_RG8B.sym} 810 410 0 0 {name=REG2 spiceprefix=X}
C {km_lib/sym/KM_RG8B.sym} 810 540 0 0 {name=REG3 spiceprefix=X}
C {km_lib/sym/KM_RG8B.sym} 810 670 0 0 {name=REG4 spiceprefix=X}
C {custom_devs/ipin.sym} 530 270 0 0 {name=g27 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 530 300 0 0 {name=g28 lab=D[7:0] pinnumber=0}
C {custom_devs/opin.sym} 530 390 0 0 {name=g29 lab=OUT[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 530 330 0 0 {name=g30 lab=INIT pinnumber=0}
C {custom_devs/title.sym} 580 190 0 0 {name=l1 author="Kenneth Martin"}
N 950 290 970 290 {lab=DLY1_[7:0]}
N 950 440 970 440 {lab=DLY2_[7:0]}
N 950 570 970 570 {lab=DLY3_[7:0]}
N 950 700 970 700 {lab=OUT[7:0]}
