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
N 190 290 210 290 {lab=B[7:0]}
N 190 200 210 200 {lab=VDD,VSS}
N 190 260 210 260 {lab=A[7:0]}
N 180 350 190 350 {lab=SUM[7:0]}
N 190 320 210 320 {lab=C[7:0]}
N 180 380 190 380 {lab=CRY[7:0]}
N 190 230 210 230 {lab=ENBL}
N 180 480 190 480 {lab=VDD,VSS}
N 170 460 190 460 {lab=ENBL}
N 250 460 270 460 {lab=ENBLB}
N 370 280 380 280 {lab=VDD,VSS}
N 360 260 380 260 {lab=ENBLB}
N 360 240 380 240 {lab=C[7:0]}
N 780 270 790 270 {lab=VDD,VSS}
N 770 230 790 230 {lab=B[7:0]}
N 770 210 790 210 {lab=A[7:0]}
N 890 210 910 210 {lab=CRY[7:0]}
N 770 390 790 390 {lab=B[7:0]}
N 770 370 790 370 {lab=A[7:0]}
N 780 430 790 430 {lab=VDD,VSS}
N 890 370 910 370 {lab=SUM[7:0]}
N 580 270 590 270 {lab=VDD,VSS}
N 650 250 790 250 {lab=CB[7:0]}
N 690 250 690 410 {lab=CB[7:0]}
N 690 410 790 410 {lab=CB[7:0]}
N 440 250 590 250 {lab=CN[7:0]}
C {custom_devs/lab1_pin.sym} 210 290 0 1 {name=g1 lab=B[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 210 200 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 210 260 0 1 {name=g3 lab=A[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 350 0 0 {name=g4 lab=SUM[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 210 320 0 1 {name=g5 lab=C[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 380 0 0 {name=g6 lab=CRY[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 210 230 0 1 {name=g7 lab=ENBL pinnumber=1}
C {custom_devs/lab_pin2.sym} 180 480 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 460 0 0 {name=g31 lab=ENBL pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 460 0 1 {name=g32 lab=ENBLB pinnumber=1}
C {custom_devs/ipin.sym} 190 200 0 0 {name=g35 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 190 260 0 0 {name=g36 lab=A[7:0] pinnumber=0}
C {custom_devs/ipin.sym} 190 290 0 0 {name=g37 lab=B[7:0] pinnumber=0}
C {custom_devs/opin.sym} 190 350 0 0 {name=g38 lab=SUM[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 190 320 0 0 {name=g39 lab=C[7:0] pinnumber=0}
C {custom_devs/opin.sym} 190 380 0 0 {name=g40 lab=CRY[7:0] pinnumber=1}
C {custom_devs/ipin.sym} 190 230 0 0 {name=g41 lab=ENBL pinnumber=0}
C {diglib28/sym/BUF16_1X1.sym} 190 430 0 0 {name=INV_CLK spiceprefix=X}
C {custom_devs/title.sym} 250 120 0 0 {name=l1 author="Kenneth Martin"}
C {cstmdig28/sym/AB_AC_BC.sym} 790 180 0 0 {name=CRG[7:0] spiceprefix=X circuit=async MODEL=AB_AC_BC}
C {cstmdig28/sym/EXOR_3X1.sym} 790 340 0 0 {name=EXOR1[7:0] spiceprefix=X circuit=async MODEL=DG_EXOR1_3X1}
C {diglib28/sym/NAND1_2X1.sym} 380 220 0 0 {name=ND[7:0] spiceprefix=X circuit=async MODEL=DG_NAND1_2X1}
C {custom_devs/lab_pin2.sym} 370 280 0 0 {name=g45 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 260 0 0 {name=g46 lab=ENBLB pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 240 0 0 {name=g47 lab=C[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 780 270 0 0 {name=g48 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 230 0 0 {name=g49 lab=B[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 210 0 0 {name=g50 lab=A[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 210 0 1 {name=g51 lab=CRY[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 390 0 0 {name=g52 lab=B[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 370 0 0 {name=g53 lab=A[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 780 430 0 0 {name=g57 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 370 0 1 {name=g58 lab=SUM[7:0] pinnumber=1}
C {diglib28/sym/BUF4_1X1.sym} 590 220 0 0 {name=BFR[7:0] spiceprefix=X circuit=async MODEL=DG_BUF4_1X1}
C {custom_devs/lab_pin2.sym} 580 270 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 460 250 0 1 {name=g9 lab=CN[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 690 320 0 1 {name=g10 lab=CB[7:0] pinnumber=1}
