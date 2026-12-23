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
N 190 330 210 330 {lab=OUT}
N 210 260 230 260 {lab=S[3:0]}
N 210 290 230 290 {lab=D[3:0]}
N 690 670 710 670 {lab=D[0:3]}
N 710 530 710 670 {lab=D[0:3]}
N 710 530 860 530 {lab=D[0:3]}
N 710 670 860 670 {lab=D[0:3]}
N 840 570 860 570 {lab=SN[0:3]}
N 1000 550 1020 550 {lab=NP[0:3]}
N 850 730 860 730 {lab=VDD,VSS}
N 1000 650 1020 650 {lab=NN[0:3]}
N 840 630 860 630 {lab=S[0:3]}
N 840 410 850 410 {lab=VDD,VSS}
N 910 390 940 390 {lab=SN[3:0]}
N 1160 450 1160 600 {lab=N0}
N 940 450 1160 450 {lab=N0}
N 940 450 940 460 {lab=N0}
N 1000 600 1160 600 {lab=N0}
N 1160 600 1260 600 {lab=N0}
N 1250 620 1260 620 {lab=VDD,VSS}
N 1320 600 1340 600 {lab=OUT}
N 830 390 850 390 {lab=S[3:0]}
N 210 225 230 225 {lab=ENBL}
N 940 740 940 760 {lab=VSS}
N 840 490 860 490 {lab=ENBL}
N 840 710 860 710 {lab=ENBL}
N 1000 510 1030 510 {lab=VDD}
N 1000 690 1030 690 {lab=COMMON_LOW}
C {custom_devs/lab1_pin.sym} 230 190 0 1 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 330 0 0 {\{name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 260 0 1 {\{name=g3 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 290 0 1 {\{name=g4 lab=D[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 690 670 0 0 {\{name=g5 lab=D[0:3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 570 0 0 {\{name=g7 lab=SN[0:3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 550 0 1 {\{name=g8 lab=NP[0:3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 850 730 0 0 {\{name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 650 0 1 {\{name=g10 lab=NN[0:3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 630 0 0 {\{name=g11 lab=S[0:3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 840 410 0 0 {\{name=g12 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 390 0 1 {\{name=g13 lab=SN[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 525 0 1 {\{name=g14 lab=N0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1250 620 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 600 0 1 {\{name=g16 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 830 390 0 0 {\{name=g17 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 230 225 0 1 {\{name=g18 lab=ENBL pinnumber=1}
C {custom_devs/lab_pin2.sym} 940 760 0 1 {\{name=g19 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 490 0 0 {\{name=g20 lab=ENBL pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 710 0 0 {\{name=g21 lab=ENBL pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 510 0 1 {\{name=g22 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 1030 690 0 1 {\{name=g23 lab=COMMON_LOW pinnumber=1}
C {custom_devs/title.sym} 190 70 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 210 330 0 0 {\{name=g27 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 210 190 0 0 {\{name=g28 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 260 0 0 {\{name=g29 lab=S[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 210 290 0 0 {\{name=g30 lab=D[3:0] pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 1260 570 0 0 {name=INV_1}
C {diglib28/sym/INV2_1X1.sym} 850 360 0 0 {name=INV0[3:0]}
C {custom_devs/ipin.sym} 210 225 0 0 {\{name=g31 lab=ENBL pinnumber=0}
C {km_lib/sym/KM_TRN_ARRY3B_12.sym} 860 460 0 0 {name=TARY[0:3]}
