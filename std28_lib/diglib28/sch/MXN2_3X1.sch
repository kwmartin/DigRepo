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
N 680 600 700 600 {lab=S}
C {custom_devs/lab1_pin.sym} 700 600 0 1 {name=g1 lab=S pinnumber=1}
N 680 630 700 630 {lab=A}
C {custom_devs/lab1_pin.sym} 700 630 0 1 {name=g2 lab=A pinnumber=1}
N 680 660 700 660 {lab=B}
C {custom_devs/lab1_pin.sym} 700 660 0 1 {name=g3 lab=B pinnumber=1}
N 680 570 700 570 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 700 570 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
N 660 690 680 690 {lab=OUT}
C {custom_devs/lab1_pin.sym} 660 690 0 0 {name=g5 lab=OUT pinnumber=1}
N 920 620 940 620 {lab=A,A,B,B}
C {custom_devs/lab1_pin.sym} 920 620 0 0 {name=g6 lab=A,A,B,B pinnumber=1}
N 920 660 940 660 {lab=SN,SN,S,S}
C {custom_devs/lab1_pin.sym} 920 660 0 0 {name=g7 lab=SN,SN,S,S pinnumber=1}
N 1080 640 1100 640 {lab=NP[0:3]}
C {custom_devs/lab1_pin.sym} 1100 640 0 1 {name=g8 lab=NP[0:3] pinnumber=1}
N 1020 810 1020 790 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1020 810 0 1 {name=g9 lab=VSS pinnumber=1}
N 930 780 940 780 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 930 780 0 0 {name=g10 lab=VDD,VSS pinnumber=1}
N 1020 590 1020 570 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1020 570 0 1 {name=g11 lab=VDD pinnumber=1}
N 1080 740 1100 740 {lab=NN[0:3]}
C {custom_devs/lab1_pin.sym} 1100 740 0 1 {name=g12 lab=NN[0:3] pinnumber=1}
N 920 720 940 720 {lab=S,S,SN,SN}
C {custom_devs/lab1_pin.sym} 920 720 0 0 {name=g13 lab=S,S,SN,SN pinnumber=1}
N 920 760 940 760 {lab=A,A,B,B}
C {custom_devs/lab1_pin.sym} 920 760 0 0 {name=g14 lab=A,A,B,B pinnumber=1}
N 970 930 980 930 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 970 930 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 1040 910 1060 910 {lab=SN}
C {custom_devs/lab1_pin.sym} 1060 910 0 1 {name=g16 lab=SN pinnumber=1}
N 960 910 980 910 {lab=S}
C {custom_devs/lab1_pin.sym} 960 910 0 0 {name=g17 lab=S pinnumber=1}
N 1080 690 1100 690 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1100 690 0 1 {name=g18 lab=OUT pinnumber=1}
C {devices/title.sym} 750 490 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 680 600 0 0 {name=g19 lab=S pinnumber=0}
C {devices/ipin.sym} 680 570 0 0 {name=g20 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 680 630 0 0 {name=g21 lab=A pinnumber=0}
C {devices/ipin.sym} 680 660 0 0 {name=g22 lab=B pinnumber=0}
C {devices/opin.sym} 680 690 0 0 {name=g23 lab=OUT pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 980 880 0 0 {name=INV0 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 940 590 0 0 {name=TARY[0:3] spiceprefix=X}
