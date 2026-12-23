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
N 180 200 200 200 {lab=VDD,VSS}
N 180 260 200 260 {lab=RST}
N 160 330 180 330 {lab=PH[0:15]}
N 180 230 200 230 {lab=ENB}
N 740 310 760 310 {lab=CN}
N 740 290 760 290 {lab=CP}
N 670 320 680 320 {lab=VDD,VSS}
N 660 300 680 300 {lab=CLK}
N 660 280 680 280 {lab=ENB}
N 180 290 200 290 {lab=CLK}
N 430 470 450 470 {lab=RST}
N 680 470 700 470 {lab=RST}
N 780 470 800 470 {lab=QN_1}
N 780 450 800 450 {lab=QP_1}
N 430 490 450 490 {lab=CP}
N 430 510 450 510 {lab=CN}
N 680 490 700 490 {lab=CP}
N 680 510 700 510 {lab=CN}
N 430 450 450 450 {lab=QN_1}
N 530 470 550 470 {lab=QN_0}
N 530 450 700 450 {lab=QP_0}
N 980 480 1000 480 {lab=RST}
N 1080 480 1100 480 {lab=PH[8:15]}
N 1080 460 1100 460 {lab=PH[0:7]}
N 980 500 1000 500 {lab=QP_1}
N 980 520 1000 520 {lab=QN_1}
N 980 460 1000 460 {lab=PH[15],PH[0:6]}
N 440 530 450 530 {lab=VDD,VSS}
N 690 530 700 530 {lab=VDD,VSS}
N 990 540 1000 540 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 200 200 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 260 0 1 {name=g2 lab=RST pinnumber=1}
C {custom_devs/lab1_pin.sym} 160 330 0 0 {name=g6 lab=PH[0:15] pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 230 0 1 {name=g8 lab=ENB pinnumber=1}
C {custom_devs/title.sym} 250 120 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 180 200 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 180 330 0 0 {name=g[0:7] lab=PH[0:15] pinnumber=1}
C {custom_devs/ipin.sym} 180 260 0 0 {name=g12 lab=RST pinnumber=0}
C {custom_devs/ipin.sym} 180 230 0 0 {name=g13 lab=ENB pinnumber=0}
C {diglib28/sym/DER_4X2.sym} 450 420 0 0 {name=X0 spiceprefix=X circuit=sync}
C {custom_devs/lab1_pin.sym} 760 310 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 760 290 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 670 320 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 300 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 280 0 0 {\{name=g11 lab=ENB pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 290 0 1 {name=g14 lab=CLK pinnumber=1}
C {custom_devs/ipin.sym} 180 290 0 0 {name=g15 lab=CLK pinnumber=0}
C {custom_devs/lab1_pin.sym} 430 470 0 0 {\{name=g11 lab=RST pinnumber=1}
C {diglib28/sym/DER_4X2.sym} 700 420 0 0 {name=X1 spiceprefix=X circuit=sync}
C {custom_devs/lab1_pin.sym} 680 470 0 0 {\{name=g11 lab=RST pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 470 0 1 {\{name=g5 lab=QN_1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 450 0 1 {\{name=g6 lab=QP_1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 490 0 0 {\{name=g11 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 510 0 0 {\{name=g11 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 490 0 0 {\{name=g11 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 510 0 0 {\{name=g11 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 430 450 0 0 {\{name=g11 lab=QN_1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 470 0 1 {\{name=g5 lab=QN_0 pinnumber=1}
C {custom_devs/lab1_wire.sym} 560 450 0 1 {\{name=g5 lab=QP_0 ]pinnumber=1}
C {diglib28/sym/DER_4X2.sym} 1000 430 0 0 {name=D[0:7] spiceprefix=X circuit=sync}
C {custom_devs/lab1_pin.sym} 980 480 0 0 {\{name=g11 lab=RST pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 480 0 1 {\{name=g5 lab=PH[8:15] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 460 0 1 {\{name=g6 lab=PH[0:7] pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 500 0 0 {\{name=g11 lab=QP_1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 520 0 0 {\{name=g11 lab=QN_1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 460 0 0 {\{name=g11 lab=PH[15],PH[0:6] pinnumber=1}
C {diglib28/sym/SE2DIFF_1X2.sym} 680 270 0 0 {name=S2DIFF spiceprefix=X circuit=async}
C {custom_devs/lab_pin2.sym} 440 530 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 690 530 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 540 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
