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
N 690 430 710 430 {lab=B[23:0]}
N 690 340 710 340 {lab=VDD,VSS}
N 690 400 710 400 {lab=A[23:0]}
N 680 490 690 490 {lab=SUM[24:0]}
N 690 460 710 460 {lab=C[23:0]}
N 680 520 690 520 {lab=CRY[24:0]}
N 690 370 710 370 {lab=ENBL}
N 1040 830 1060 830 {lab=SUM[24]}
N 960 830 980 830 {lab=SUM[23]}
N 970 850 980 850 {lab=VDD,VSS}
N 940 380 960 380 {lab=A[23:16]}
N 950 440 960 440 {lab=VDD,VSS}
N 940 400 960 400 {lab=B[23:16]}
N 940 420 960 420 {lab=C[23:16]}
N 940 360 960 360 {lab=ENBC}
N 940 570 960 570 {lab=C[15:8]}
N 940 550 960 550 {lab=B[15:8]}
N 950 590 960 590 {lab=VDD,VSS}
N 940 530 960 530 {lab=A[15:8]}
N 940 510 960 510 {lab=ENBC}
N 940 670 960 670 {lab=ENBC}
N 940 690 960 690 {lab=A[7:0]}
N 950 750 960 750 {lab=VDD,VSS}
N 940 710 960 710 {lab=B[7:0]}
N 940 730 960 730 {lab=C[7:0]}
N 1100 710 1120 710 {lab=SUM[7:0]}
N 1100 730 1120 730 {lab=CRY[8:1]}
N 1100 550 1120 550 {lab=SUM[15:8]}
N 1100 570 1120 570 {lab=CRY[16:9]}
N 1100 400 1120 400 {lab=SUM[23:16]}
N 1100 420 1120 420 {lab=CRY[24:17]}
N 630 780 640 780 {lab=VDD,VSS}
N 700 760 720 760 {lab=H0}
N 1040 920 1060 920 {lab=CRY[0]}
N 960 920 980 920 {lab=H0}
N 970 940 980 940 {lab=VDD,VSS}
N 740 620 760 620 {lab=ENBC}
N 660 620 680 620 {lab=ENBL}
N 670 640 680 640 {lab=VDD,VSS}
C {custom_devs/lab1_pin.sym} 710 430 0 1 {name=g1 lab=B[23:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 710 340 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 400 0 1 {name=g3 lab=A[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 490 0 0 {name=g4 lab=SUM[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 460 0 1 {name=g5 lab=C[23:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 520 0 0 {name=g6 lab=CRY[24:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 710 370 0 1 {name=g7 lab=ENBL pinnumber=1}
C {custom_devs/lab1_pin.sym} 1060 830 0 1 {name=g8 lab=SUM[24] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 830 0 0 {name=g9 lab=SUM[23] pinnumber=1}
C {custom_devs/lab_pin2.sym} 970 850 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 380 0 0 {name=g14 lab=A[23:16] pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 440 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 400 0 0 {name=g16 lab=B[23:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 420 0 0 {name=g17 lab=C[23:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 360 0 0 {name=g18 lab=ENBC pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 570 0 0 {name=g19 lab=C[15:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 550 0 0 {name=g20 lab=B[15:8] pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 590 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 530 0 0 {name=g22 lab=A[15:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 510 0 0 {name=g23 lab=ENBC pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 670 0 0 {name=g24 lab=ENBC pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 690 0 0 {name=g25 lab=A[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 750 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 710 0 0 {name=g27 lab=B[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 730 0 0 {name=g28 lab=C[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 710 0 1 {name=g29 lab=SUM[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 730 0 1 {name=g30 lab=CRY[8:1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 550 0 1 {name=g31 lab=SUM[15:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 570 0 1 {name=g32 lab=CRY[16:9] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 400 0 1 {name=g33 lab=SUM[23:16] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 420 0 1 {name=g34 lab=CRY[24:17] pinnumber=1}
C {custom_devs/ipin.sym} 690 340 0 0 {name=g35 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 690 400 0 0 {name=g36 lab=A[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 690 430 0 0 {name=g37 lab=B[23:0] pinnumber=0}
C {custom_devs/opin.sym} 690 490 0 0 {name=g38 lab=SUM[24:0] pinnumber=1}
C {custom_devs/ipin.sym} 690 460 0 0 {name=g39 lab=C[23:0] pinnumber=0}
C {custom_devs/opin.sym} 690 520 0 0 {name=g40 lab=CRY[24:0] pinnumber=1}
C {custom_devs/ipin.sym} 690 370 0 0 {name=g41 lab=ENBL pinnumber=0}
C {diglib28/sym/BUF4_1X1.sym} 980 800 0 0 {name=BUF_0 spiceprefix=X}
C {custom_devs/title.sym} 740 260 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/CSA8S_A2S1EM1.sym} 960 330 0 0 {name=CSSLC2 circuit=async}
C {km_lib/sym/CSA8S_A2S1EM1.sym} 960 480 0 0 {name=CSSLC3 circuit=async}
C {km_lib/sym/CSA8S_A2S1EM1.sym} 960 640 0 0 {name=CSSLC4 circuit=async}
C {custom_devs/lab_pin2.sym} 630 780 0 0 {name=g102 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 760 0 1 {name=g103 lab=H0 pinnumber=1}
C {diglib28/sym/TI_HI.sym} 640 730 0 0 {name=TIHI0 spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1060 920 0 1 {name=g11 lab=CRY[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 920 0 0 {name=g12 lab=H0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 970 940 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF4_1X1.sym} 980 890 0 0 {name=BUF_1 spiceprefix=X}
C {custom_devs/lab1_pin.sym} 760 620 0 1 {name=g42 lab=ENBC pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 620 0 0 {name=g43 lab=ENBL pinnumber=1}
C {custom_devs/lab_pin2.sym} 670 640 0 0 {name=g44 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF16_1X1.sym} 680 590 0 0 {name=BUF_2 spiceprefix=X}
