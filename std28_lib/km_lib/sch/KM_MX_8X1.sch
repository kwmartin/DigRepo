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
N 510 660 530 660 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 530 660 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 490 750 510 750 {lab=OUT}
C {custom_devs/lab1_pin.sym} 490 750 0 0 {name=g2 lab=OUT pinnumber=1}
N 510 690 530 690 {lab=S[7:0]}
C {custom_devs/lab1_pin.sym} 530 690 0 1 {name=g3 lab=S[7:0] pinnumber=1}
N 510 720 530 720 {lab=D[7:0]}
C {custom_devs/lab1_pin.sym} 530 720 0 1 {name=g4 lab=D[7:0] pinnumber=1}
N 720 1000 740 1000 {lab=D[0:7]}
N 740 1000 740 860 {lab=D[0:7]}
N 740 860 880 860 {lab=D[0:7]}
N 740 1000 880 1000 {lab=D[0:7]}
C {custom_devs/lab1_pin.sym} 720 1000 0 0 {name=g5 lab=D[0:7] pinnumber=1}
N 860 900 880 900 {lab=SN[0:7]}
C {custom_devs/lab1_pin.sym} 860 900 0 0 {name=g6 lab=SN[0:7] pinnumber=1}
N 1020 880 1040 880 {lab=NP[0:7]}
C {custom_devs/lab1_pin.sym} 1040 880 0 1 {name=g7 lab=NP[0:7] pinnumber=1}
N 960 1050 960 1030 {lab=VSS}
C {custom_devs/lab_pin2.sym} 960 1050 0 1 {name=g8 lab=VSS pinnumber=1}
N 870 1020 880 1020 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 870 1020 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
N 960 830 960 810 {lab=VDD}
C {custom_devs/lab_pin2.sym} 960 810 0 1 {name=g10 lab=VDD pinnumber=1}
N 1020 980 1040 980 {lab=NN[0:7]}
C {custom_devs/lab1_pin.sym} 1040 980 0 1 {name=g11 lab=NN[0:7] pinnumber=1}
N 860 960 880 960 {lab=S[0:7]}
C {custom_devs/lab1_pin.sym} 860 960 0 0 {name=g12 lab=S[0:7] pinnumber=1}
N 900 720 910 720 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 900 720 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
N 970 700 990 700 {lab=SN[7:0]}
C {custom_devs/lab1_pin.sym} 990 700 0 1 {name=g14 lab=SN[7:0] pinnumber=1}
N 1020 930 1160 930 {lab=N0}
C {custom_devs/lab1_wire.sym} 1090 930 0 0 {name=g15 lab=N0 pinnumber=1}
N 1150 950 1160 950 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1150 950 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
N 1220 930 1240 930 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1240 930 0 1 {name=g17 lab=OUT pinnumber=1}
N 890 700 910 700 {lab=S[7:0]}
C {custom_devs/lab1_pin.sym} 890 700 0 0 {name=g18 lab=S[7:0] pinnumber=1}
C {custom_devs/title.sym} 580 580 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 510 750 0 0 {name=g19 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 510 660 0 0 {name=g20 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 510 690 0 0 {name=g21 lab=S[7:0] pinnumber=0}
C {custom_devs/ipin.sym} 510 720 0 0 {name=g22 lab=D[7:0] pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 1160 900 0 0 {name=INV_1 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 880 830 0 0 {name=TARY[0:7] spiceprefix=X}
C {diglib28/sym/INV1_1X1.sym} 910 670 0 0 {name=INV0[7:0] spiceprefix=X}
