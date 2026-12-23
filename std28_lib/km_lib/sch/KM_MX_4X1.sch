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
N 250 95 270 95 {lab=VDD,VSS}
N 1965 125 1985 125 {lab=OUT}
N 250 125 270 125 {lab=S[3:0]}
N 250 155 270 155 {lab=D[3:0]}
N 720 1020 740 1020 {lab=D[0:3]}
N 740 880 740 1020 {lab=D[0:3]}
N 740 880 890 880 {lab=D[0:3]}
N 740 1020 890 1020 {lab=D[0:3]}
N 870 920 890 920 {lab=SN[0:3]}
N 1030 900 1050 900 {lab=NP[0:3]}
N 970 1050 970 1070 {lab=VSS}
N 880 1040 890 1040 {lab=VDD,VSS}
N 970 830 970 850 {lab=VDD}
N 1030 1000 1050 1000 {lab=NN[0:3]}
N 870 980 890 980 {lab=S[0:3]}
N 910 720 920 720 {lab=VDD,VSS}
N 980 700 1010 700 {lab=SN[3:0]}
N 1030 950 1170 950 {lab=N0}
N 1160 970 1170 970 {lab=VDD,VSS}
N 1230 950 1250 950 {lab=OUT}
N 900 700 920 700 {lab=S[3:0]}
C {custom_devs/lab_pin2.sym} 270 95 0 1 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1965 125 0 0 {\{name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 125 0 1 {\{name=g3 lab=S[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 155 0 1 {\{name=g4 lab=D[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 1020 0 0 {\{name=g5 lab=D[0:3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 920 0 0 {\{name=g7 lab=SN[0:3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 900 0 1 {\{name=g8 lab=NP[0:3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 970 1070 0 1 {\{name=g9 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 880 1040 0 0 {\{name=g10 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 970 830 0 1 {\{name=g11 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 1000 0 1 {\{name=g12 lab=NN[0:3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 980 0 0 {\{name=g13 lab=S[0:3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 910 720 0 0 {\{name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1010 700 0 1 {\{name=g15 lab=SN[3:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1100 950 0 0 {\{name=g16 lab=N0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1160 970 0 0 {\{name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1250 950 0 1 {\{name=g18 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 700 0 0 {\{name=g19 lab=S[3:0] pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 1985 125 0 0 {\{name=g20 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 250 95 0 0 {\{name=g21 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 250 125 0 0 {\{name=g22 lab=S[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 250 155 0 0 {\{name=g23 lab=D[3:0] pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 1170 920 0 0 {name=INV_1}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 890 850 0 0 {name=TARY[0:3] spiceprefix=X NF=1 $ARRAY=4}
C {diglib28/sym/INV1_1X1.sym} 920 670 0 0 {name=INV[3:0] MODEL=DG_INV2_1X1}
