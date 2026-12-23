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
N 970 600 980 600 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 970 600 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
N 970 820 980 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 970 820 0 0 {name=g2 lab=VDD,VSS pinnumber=1}
N 1000 690 1010 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1000 690 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 1070 670 1090 670 {lab=CRY[0]}
C {custom_devs/lab1_pin.sym} 1090 670 0 1 {name=g4 lab=CRY[0] pinnumber=1}
N 1000 930 1010 930 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1000 930 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
N 990 910 1010 910 {lab=SUM[23]}
C {custom_devs/lab1_pin.sym} 990 910 0 0 {name=g6 lab=SUM[23] pinnumber=1}
N 710 670 720 670 {lab=CRY[24:0]}
C {custom_devs/lab1_pin.sym} 710 670 0 0 {name=g7 lab=CRY[24:0] pinnumber=1}
N 720 610 740 610 {lab=C[23:0]}
C {custom_devs/lab1_pin.sym} 740 610 0 1 {name=g8 lab=C[23:0] pinnumber=1}
N 710 640 720 640 {lab=SUM[24:0]}
C {custom_devs/lab1_pin.sym} 710 640 0 0 {name=g9 lab=SUM[24:0] pinnumber=1}
N 720 580 740 580 {lab=B[23:0]}
C {custom_devs/lab1_pin.sym} 740 580 0 1 {name=g10 lab=B[23:0] pinnumber=1}
N 720 520 740 520 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 520 0 1 {name=g11 lab=VDD,VSS pinnumber=1}
N 720 550 740 550 {lab=A[23:0]}
C {custom_devs/lab1_pin.sym} 740 550 0 1 {name=g12 lab=A[23:0] pinnumber=1}
N 960 580 980 580 {lab=C[23:0]}
C {custom_devs/lab1_pin.sym} 960 580 0 0 {name=g13 lab=C[23:0] pinnumber=1}
N 960 560 980 560 {lab=B[23:0]}
C {custom_devs/lab1_pin.sym} 960 560 0 0 {name=g14 lab=B[23:0] pinnumber=1}
N 960 540 980 540 {lab=A[23:0]}
C {custom_devs/lab1_pin.sym} 960 540 0 0 {name=g15 lab=A[23:0] pinnumber=1}
N 1100 540 1120 540 {lab=CRY[24:1]}
C {custom_devs/lab1_pin.sym} 1120 540 0 1 {name=g16 lab=CRY[24:1] pinnumber=1}
N 960 760 980 760 {lab=A[23:0]}
C {custom_devs/lab1_pin.sym} 960 760 0 0 {name=g17 lab=A[23:0] pinnumber=1}
N 960 780 980 780 {lab=B[23:0]}
C {custom_devs/lab1_pin.sym} 960 780 0 0 {name=g18 lab=B[23:0] pinnumber=1}
N 960 800 980 800 {lab=C[23:0]}
C {custom_devs/lab1_pin.sym} 960 800 0 0 {name=g19 lab=C[23:0] pinnumber=1}
N 1080 760 1100 760 {lab=SUM[23:0]}
C {custom_devs/lab1_pin.sym} 1100 760 0 1 {name=g20 lab=SUM[23:0] pinnumber=1}
N 1070 910 1090 910 {lab=SUM[24]}
C {custom_devs/lab1_pin.sym} 1090 910 0 1 {name=g21 lab=SUM[24] pinnumber=1}
C {diglib28/sym/TI_HI.sym} 1010 640 0 0 {name=TILO_0 spiceprefix=X}
C {diglib28/sym/BUF4_1X1.sym} 1010 880 0 0 {name=BUF_1 spiceprefix=X}
C {custom_devs/opin.sym} 720 670 0 0 {name=g22 lab=CRY[24:0] pinnumber=1}
C {custom_devs/ipin.sym} 720 610 0 0 {name=g23 lab=C[23:0] pinnumber=0}
C {custom_devs/opin.sym} 720 640 0 0 {name=g24 lab=SUM[24:0] pinnumber=1}
C {custom_devs/ipin.sym} 720 520 0 0 {name=g25 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 720 550 0 0 {name=g26 lab=A[23:0] pinnumber=0}
C {custom_devs/ipin.sym} 720 580 0 0 {name=g27 lab=B[23:0] pinnumber=0}
C {cstmdig28/sym/EXNOR_3X1.sym} 980 730 0 0 {name=EXOR[23:0] spiceprefix=X}
C {cstmdig28/sym/AB_ANC_BNC.sym} 980 510 0 0 {name=AB_AC_BC[24:1] spiceprefix=X}
C {custom_devs/title.sym} 770 440 0 0 {name=l1 author="Kenneth Martin"}
