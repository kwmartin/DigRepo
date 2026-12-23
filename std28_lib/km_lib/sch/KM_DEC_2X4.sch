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
N 210 190 230 190 {lab=VDD,VSS}
N 210 220 230 220 {lab=D[1:0]}
N 620 470 640 470 {lab=D[1]}
N 700 470 720 470 {lab=D1_M}
N 700 400 720 400 {lab=D0_M}
N 620 400 640 400 {lab=D[0]}
N 880 750 900 750 {lab=D[0]}
N 880 770 900 770 {lab=D[1]}
N 880 630 900 630 {lab=D0_M}
N 880 650 900 650 {lab=D[1]}
N 880 530 900 530 {lab=D1_M}
N 880 410 900 410 {lab=D1_M}
N 880 390 900 390 {lab=D0_M}
N 880 510 900 510 {lab=D[0]}
N 190 250 210 250 {lab=S[3:0]}
N 950 760 970 760 {lab=S[3]}
N 950 640 970 640 {lab=S[2]}
N 950 520 970 520 {lab=S[1]}
N 950 400 970 400 {lab=S[0]}
N 630 490 640 490 {lab=VDD,VSS}
N 630 420 640 420 {lab=VDD,VSS}
N 890 790 900 790 {lab=VDD,VSS}
N 890 670 900 670 {lab=VDD,VSS}
N 890 550 900 550 {lab=VDD,VSS}
N 890 430 900 430 {lab=VDD,VSS}
N 430 250 440 250 {lab=VDD,VSS}
N 430 350 440 350 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 230 190 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 220 0 1 {name=g2 lab=D[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 470 0 0 {name=g3 lab=D[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 470 0 1 {name=g4 lab=D1_M pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 400 0 1 {name=g5 lab=D0_M pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 400 0 0 {name=g6 lab=D[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 750 0 0 {name=g7 lab=D[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 770 0 0 {name=g8 lab=D[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 630 0 0 {name=g9 lab=D0_M pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 650 0 0 {name=g10 lab=D[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 530 0 0 {name=g11 lab=D1_M pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 410 0 0 {name=g12 lab=D1_M pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 390 0 0 {name=g13 lab=D0_M pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 510 0 0 {name=g14 lab=D[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 250 0 0 {name=g15 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 760 0 1 {name=g16 lab=S[3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 640 0 1 {name=g17 lab=S[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 520 0 1 {name=g18 lab=S[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 400 0 1 {name=g19 lab=S[0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 630 490 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 630 420 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 790 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 670 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 550 0 0 {name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 430 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 430 250 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 430 350 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 210 250 0 0 {name=g28 lab=S[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g29 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 220 0 0 {name=g30 lab=D[1:0] pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 640 440 0 0 {name=INV_1 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 640 370 0 0 {name=INV_2 spiceprefix=X}
C {diglib28/sym/AND2_2X1.sym} 900 370 0 0 {name=AND_3 spiceprefix=X}
C {diglib28/sym/AND2_2X1.sym} 900 490 0 0 {name=AND_4 spiceprefix=X}
C {diglib28/sym/AND2_2X1.sym} 900 610 0 0 {name=AND_5 spiceprefix=X}
C {diglib28/sym/AND2_2X1.sym} 900 730 0 0 {name=AND_6 spiceprefix=X}
C {km_lib/sym/KM_DMMYP2.sym} 440 200 0 0 {name=DMY[0:1] spiceprefix=X}
C {km_lib/sym/KM_DMMYP4.sym} 440 300 0 0 {name=DMY[6:7] spiceprefix=X}
