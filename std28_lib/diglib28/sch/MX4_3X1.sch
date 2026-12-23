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
N 1430 770 1450 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1450 770 0 1 {name=g1 lab=OUT pinnumber=1}
N 1160 770 1370 770 {lab=N0}
C {custom_devs/lab1_wire.sym} 1265 770 0 0 {name=g2 lab=N0 pinnumber=1}
N 1360 790 1370 790 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1360 790 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
N 790 680 810 680 {lab=S}
C {custom_devs/lab1_pin.sym} 810 680 0 1 {name=g4 lab=S pinnumber=1}
N 790 710 810 710 {lab=A}
C {custom_devs/lab1_pin.sym} 810 710 0 1 {name=g5 lab=A pinnumber=1}
N 790 740 810 740 {lab=B}
C {custom_devs/lab1_pin.sym} 810 740 0 1 {name=g6 lab=B pinnumber=1}
N 790 650 810 650 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 810 650 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
N 770 770 790 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 770 770 0 0 {name=g8 lab=OUT pinnumber=1}
N 1160 720 1180 720 {lab=NP[0:1]}
C {custom_devs/lab1_pin.sym} 1180 720 0 1 {name=g9 lab=NP[0:1] pinnumber=1}
N 1100 890 1100 870 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1100 890 0 1 {name=g10 lab=VSS pinnumber=1}
N 1010 860 1020 860 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1010 860 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
N 1100 670 1100 650 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1100 650 0 1 {name=g12 lab=VDD pinnumber=1}
N 1160 820 1180 820 {lab=NN[0:1]}
C {custom_devs/lab1_pin.sym} 1180 820 0 1 {name=g13 lab=NN[0:1] pinnumber=1}
N 1050 1010 1060 1010 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1050 1010 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
N 1120 990 1140 990 {lab=SN}
C {custom_devs/lab1_pin.sym} 1140 990 0 1 {name=g15 lab=SN pinnumber=1}
N 1040 990 1060 990 {lab=S}
C {custom_devs/lab1_pin.sym} 1040 990 0 0 {name=g16 lab=S pinnumber=1}
N 1000 740 1020 740 {lab=A,B}
C {custom_devs/lab1_pin.sym} 1000 740 0 0 {name=g17 lab=A,B pinnumber=1}
N 1000 700 1020 700 {lab=SN,S}
C {custom_devs/lab1_pin.sym} 1000 700 0 0 {name=g18 lab=SN,S pinnumber=1}
N 1000 840 1020 840 {lab=S,SN}
C {custom_devs/lab1_pin.sym} 1000 840 0 0 {name=g19 lab=S,SN pinnumber=1}
N 1000 800 1020 800 {lab=A,B}
C {custom_devs/lab1_pin.sym} 1000 800 0 0 {name=g20 lab=A,B pinnumber=1}
C {custom_devs/title.sym} 860 570 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/INV4_1X1.sym} 1370 740 0 0 {name=INV_1 spiceprefix=X}
C {custom_devs/ipin.sym} 790 680 0 0 {name=g21 lab=S pinnumber=0}
C {custom_devs/ipin.sym} 790 650 0 0 {name=g22 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 790 710 0 0 {name=g23 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 790 740 0 0 {name=g24 lab=B pinnumber=0}
C {custom_devs/opin.sym} 790 770 0 0 {name=g25 lab=OUT pinnumber=1}
C {diglib28/sym/INV1_1X1.sym} 1060 960 0 0 {name=INV0 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 1020 670 0 0 {name=TARY[0:1] spiceprefix=X}
