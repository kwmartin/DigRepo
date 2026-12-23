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
N 1000 950 1020 950 {lab=S}
C {custom_devs/lab1_pin.sym} 1000 950 0 0 {name=g1 lab=S pinnumber=1}
N 1080 950 1100 950 {lab=SN}
C {custom_devs/lab1_pin.sym} 1100 950 0 1 {name=g2 lab=SN pinnumber=1}
N 1270 730 1290 730 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1290 730 0 1 {name=g3 lab=OUT pinnumber=1}
N 1120 730 1210 730 {lab=N0}
C {custom_devs/lab1_wire.sym} 1175 730 0 0 {name=g4 lab=N0 pinnumber=1}
N 1010 970 1020 970 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1010 970 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
N 1200 750 1210 750 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1200 750 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 750 610 770 610 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 770 610 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
N 750 700 770 700 {lab=B}
C {custom_devs/lab1_pin.sym} 770 700 0 1 {name=g8 lab=B pinnumber=1}
N 750 670 770 670 {lab=A}
C {custom_devs/lab1_pin.sym} 770 670 0 1 {name=g9 lab=A pinnumber=1}
N 730 730 750 730 {lab=OUT}
C {custom_devs/lab1_pin.sym} 730 730 0 0 {name=g10 lab=OUT pinnumber=1}
N 750 640 770 640 {lab=S}
C {custom_devs/lab1_pin.sym} 770 640 0 1 {name=g11 lab=S pinnumber=1}
N 960 660 980 660 {lab=A,B}
C {custom_devs/lab1_pin.sym} 960 660 0 0 {name=g12 lab=A,B pinnumber=1}
N 960 700 980 700 {lab=SN,S}
C {custom_devs/lab1_pin.sym} 960 700 0 0 {name=g13 lab=SN,S pinnumber=1}
N 1120 680 1140 680 {lab=NP[0:1]}
C {custom_devs/lab_wire3.sym} 1140 680 0 0 {name=g14 lab=NP[0:1] pinnumber=1}
N 1060 850 1060 830 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1060 850 0 1 {name=g15 lab=VSS pinnumber=1}
N 970 820 980 820 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 970 820 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
N 1060 630 1060 610 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1060 610 0 1 {name=g17 lab=VDD pinnumber=1}
N 1120 780 1140 780 {lab=NN[0:1]}
C {custom_devs/lab1_pin.sym} 1140 780 0 1 {name=g18 lab=NN[0:1] pinnumber=1}
N 960 760 980 760 {lab=S,SN}
C {custom_devs/lab1_pin.sym} 960 760 0 0 {name=g19 lab=S,SN pinnumber=1}
N 960 800 980 800 {lab=A,B}
C {custom_devs/lab1_pin.sym} 960 800 0 0 {name=g20 lab=A,B pinnumber=1}
C {custom_devs/title.sym} 820 530 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/INV1_1X1.sym} 1020 920 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV1_1X1.sym} 1210 700 0 0 {name=INV_2 spiceprefix=X}
C {custom_devs/ipin.sym} 750 610 0 0 {name=g21 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 750 670 0 0 {name=g22 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 750 700 0 0 {name=g23 lab=B pinnumber=0}
C {custom_devs/opin.sym} 750 730 0 0 {name=g24 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 750 640 0 0 {name=g25 lab=S pinnumber=0}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 980 630 0 0 {name=TARY[0:1] spiceprefix=X}
