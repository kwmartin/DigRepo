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
N 700 590 720 590 {lab=SN}
C {custom_devs/lab1_pin.sym} 720 590 0 1 {name=g1 lab=SN pinnumber=1}
N 700 620 720 620 {lab=A}
C {custom_devs/lab1_pin.sym} 720 620 0 1 {name=g2 lab=A pinnumber=1}
N 700 650 720 650 {lab=B}
C {custom_devs/lab1_pin.sym} 720 650 0 1 {name=g3 lab=B pinnumber=1}
N 700 560 720 560 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 720 560 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
N 680 680 700 680 {lab=OUT}
C {custom_devs/lab1_pin.sym} 680 680 0 0 {name=g5 lab=OUT pinnumber=1}
N 1070 630 1090 630 {lab=NP[0:1]}
C {custom_devs/lab1_pin.sym} 1090 630 0 1 {name=g6 lab=NP[0:1] pinnumber=1}
N 1010 800 1010 780 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1010 800 0 1 {name=g7 lab=VSS pinnumber=1}
N 920 770 930 770 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 920 770 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
N 1010 580 1010 560 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1010 560 0 1 {name=g9 lab=VDD pinnumber=1}
N 1070 730 1090 730 {lab=NN[0:1]}
C {custom_devs/lab1_pin.sym} 1090 730 0 1 {name=g10 lab=NN[0:1] pinnumber=1}
N 960 920 970 920 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 960 920 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
N 1030 900 1050 900 {lab=S}
C {custom_devs/lab1_pin.sym} 1050 900 0 1 {name=g12 lab=S pinnumber=1}
N 950 900 970 900 {lab=SN}
C {custom_devs/lab1_pin.sym} 950 900 0 0 {name=g13 lab=SN pinnumber=1}
N 1070 680 1230 680 {lab=N0}
C {custom_devs/lab1_wire.sym} 1150 680 0 0 {name=g14 lab=N0 pinnumber=1}
N 1220 700 1230 700 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1220 700 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 1290 680 1310 680 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1310 680 0 1 {name=g16 lab=OUT pinnumber=1}
N 910 650 930 650 {lab=A,B}
C {custom_devs/lab1_pin.sym} 910 650 0 0 {name=g17 lab=A,B pinnumber=1}
N 910 610 930 610 {lab=SN,S}
C {custom_devs/lab1_pin.sym} 910 610 0 0 {name=g18 lab=SN,S pinnumber=1}
N 910 750 930 750 {lab=S,SN}
C {custom_devs/lab1_pin.sym} 910 750 0 0 {name=g19 lab=S,SN pinnumber=1}
N 910 710 930 710 {lab=A,B}
C {custom_devs/lab1_pin.sym} 910 710 0 0 {name=g20 lab=A,B pinnumber=1}
C {devices/title.sym} 770 480 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 700 590 0 0 {name=g21 lab=SN pinnumber=0}
C {devices/ipin.sym} 700 560 0 0 {name=g22 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 700 620 0 0 {name=g23 lab=A pinnumber=0}
C {devices/ipin.sym} 700 650 0 0 {name=g24 lab=B pinnumber=0}
C {devices/opin.sym} 700 680 0 0 {name=g25 lab=OUT pinnumber=1}
C {diglib28/sym/INV1_1X1.sym} 970 870 0 0 {name=INV0 spiceprefix=X}
C {diglib28/sym/INV4_1X1.sym} 1230 650 0 0 {name=INV1 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 930 580 0 0 {name=TARY[0:1] spiceprefix=X}
