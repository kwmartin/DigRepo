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
N 200 730 230 730 {lab=OUT[15:0]}
N 220 170 250 170 {lab=VDDA,VSSA}
N 220 200 240 200 {lab=S[3:0]}
N 530 530 540 530 {lab=VDDA,VSSA}
N 520 190 540 190 {lab=S[3:0]}
N 520 210 540 210 {lab=D[15][15:0]}
N 520 230 540 230 {lab=D[14][15:0]}
N 520 250 540 250 {lab=D[13][15:0]}
N 520 270 540 270 {lab=D[12][15:0]}
N 520 290 540 290 {lab=D[11][15:0]}
N 520 310 540 310 {lab=D[10][15:0]}
N 520 330 540 330 {lab=D[9][15:0]}
N 520 350 540 350 {lab=D[8][15:0]}
N 520 370 540 370 {lab=D[7][15:0]}
N 520 390 540 390 {lab=D[6][15:0]}
N 520 410 540 410 {lab=D[5][15:0]}
N 520 430 540 430 {lab=D[4][15:0]}
N 520 450 540 450 {lab=D[3][15:0]}
N 520 470 540 470 {lab=D[2][15:0]}
N 520 490 540 490 {lab=D[1][15:0]}
N 520 510 540 510 {lab=D[0][15:0]}
N 660 190 680 190 {lab=OUT[15:0]}
N 220 230 240 230 {lab=D[15][15:0]}
N 220 260 240 260 {lab=D[14][15:0]}
N 220 290 240 290 {lab=D[13][15:0]}
N 220 320 240 320 {lab=D[12][15:0]}
N 220 350 240 350 {lab=D[11][15:0]}
N 220 380 240 380 {lab=D[10][15:0]}
N 220 410 240 410 {lab=D[9][15:0]}
N 220 440 240 440 {lab=D[8][15:0]}
N 220 470 240 470 {lab=D[7][15:0]}
N 220 500 240 500 {lab=D[6][15:0]}
N 220 530 240 530 {lab=D[5][15:0]}
N 220 560 240 560 {lab=D[4][15:0]}
N 220 590 240 590 {lab=D[3][15:0]}
N 220 620 240 620 {lab=D[2][15:0]}
N 220 650 240 650 {lab=D[1][15:0]}
N 220 680 240 680 {lab=D[0][15:0]}
C {custom_devs/title.sym} 230 80 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 200 730 0 0 {\{name=g10 lab=OUT[15:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 170 0 1 {\{name=g13 lab=VDDA,VSSA pinnumber=1}
C {custom_devs/opin.sym} 230 730 0 0 {\{name=g24 lab=OUT[15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 170 0 0 {\{name=g26 lab=VDDA,VSSA pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 200 0 1 {name=g3 lab=S[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 200 0 0 {name=g5 lab=S[3:0] pinnumber=0}
C {km_lib/sym/KM_MX_16X16C.sym} 540 160 0 0 {name=X1 spiceprefix=X circuit=async}
C {custom_devs/lab_pin2.sym} 530 530 0 0 {\{name=g1 lab=VDDA,VSSA pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 190 0 0 {name=g6 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 210 0 0 {name=g7 lab=D[15][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 230 0 0 {name=g8 lab=D[14][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 250 0 0 {name=g9 lab=D[13][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 270 0 0 {name=g10 lab=D[12][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 290 0 0 {name=g11 lab=D[11][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 310 0 0 {name=g12 lab=D[10][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 330 0 0 {name=g13 lab=D[9][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 350 0 0 {name=g14 lab=D[8][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 370 0 0 {name=g15 lab=D[7][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 390 0 0 {name=g16 lab=D[6][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 410 0 0 {name=g17 lab=D[5][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 430 0 0 {name=g18 lab=D[4][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 450 0 0 {name=g19 lab=D[3][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 470 0 0 {name=g20 lab=D[2][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 490 0 0 {name=g21 lab=D[1][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 510 0 0 {name=g22 lab=D[0][15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 190 0 1 {\{name=g3 lab=OUT[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g1 lab=D[15][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 230 0 0 {name=g2 lab=D[15][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 260 0 1 {name=g23 lab=D[14][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 260 0 0 {name=g24 lab=D[14][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 290 0 1 {name=g25 lab=D[13][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 290 0 0 {name=g26 lab=D[13][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 320 0 1 {name=g27 lab=D[12][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 320 0 0 {name=g28 lab=D[12][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 350 0 1 {name=g29 lab=D[11][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 350 0 0 {name=g30 lab=D[11][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 380 0 1 {name=g31 lab=D[10][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 380 0 0 {name=g32 lab=D[10][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 410 0 1 {name=g33 lab=D[9][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 410 0 0 {name=g35 lab=D[9][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 440 0 1 {name=g36 lab=D[8][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 440 0 0 {name=g37 lab=D[8][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 470 0 1 {name=g79 lab=D[7][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 470 0 0 {name=g80 lab=D[7][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 500 0 1 {name=g81 lab=D[6][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 500 0 0 {name=g82 lab=D[6][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 530 0 1 {name=g83 lab=D[5][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 530 0 0 {name=g84 lab=D[5][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 560 0 1 {name=g85 lab=D[4][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 560 0 0 {name=g86 lab=D[4][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 590 0 1 {name=g87 lab=D[3][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 590 0 0 {name=g88 lab=D[3][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 620 0 1 {name=g89 lab=D[2][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 620 0 0 {name=g90 lab=D[2][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 650 0 1 {name=g91 lab=D[1][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 650 0 0 {name=g92 lab=D[1][15:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 680 0 1 {name=g93 lab=D[0][15:0] pinnumber=1}
C {custom_devs/ipin.sym} 220 680 0 0 {name=g94 lab=D[0][15:0] pinnumber=0}
