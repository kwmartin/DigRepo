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
N 170 330 190 330 {lab=CLK}
N 170 270 190 270 {lab=INIT}
N 150 360 170 360 {lab=QP}
N 150 390 170 390 {lab=QN}
N 170 210 190 210 {lab=VDD,VSS}
N 170 240 190 240 {lab=D}
N 1110 270 1130 270 {lab=QP}
N 1110 250 1130 250 {lab=QN}
N 620 260 790 260 {lab=L_0}
N 1040 280 1050 280 {lab=VDD,VSS}
N 890 260 1050 260 {lab=L_1}
N 170 300 190 300 {lab=D0}
N 510 340 520 340 {lab=VDD,VSS}
N 500 320 520 320 {lab=CP,CN}
N 500 300 520 300 {lab=IP,IN}
N 500 280 520 280 {lab=D0}
N 770 320 790 320 {lab=CN,CP}
N 780 340 790 340 {lab=VDD,VSS}
N 770 300 790 300 {lab=IP,IN}
N 770 280 790 280 {lab=D0}
N 390 280 400 280 {lab=VDD,VSS}
N 380 260 400 260 {lab=D}
N 460 260 520 260 {lab=DN}
N 540 470 550 470 {lab=VDD,VSS}
N 530 430 550 430 {lab=DN}
N 530 450 550 450 {lab=L_1}
N 630 440 650 440 {lab=E}
N 830 460 850 460 {lab=CN}
N 830 440 850 440 {lab=CP}
N 760 470 770 470 {lab=VDD,VSS}
N 750 450 770 450 {lab=CLK}
N 750 430 770 430 {lab=E}
N 760 560 770 560 {lab=VDD,VSS}
N 750 540 770 540 {lab=INIT}
N 830 550 850 550 {lab=IN}
N 830 530 850 530 {lab=IP}
C {custom_devs/lab1_pin.sym} 190 330 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 270 0 1 {name=g2 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 360 0 0 {name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 390 0 0 {name=g4 lab=QN pinnumber=1}
C {custom_devs/lab_pin2.sym} 190 210 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 240 0 1 {name=g6 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 270 0 1 {name=g7 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 250 0 1 {name=g8 lab=QN pinnumber=1}
C {custom_devs/lab1_wire.sym} 705 260 0 0 {name=g12 lab=L_0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1040 280 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 970 260 0 0 {name=g16 lab=L_1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 300 0 1 {name=g17 lab=D0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 510 340 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 320 0 0 {name=g24 lab=CP,CN pinnumber=1}
C {custom_devs/lab_wire3.sym} 500 300 0 0 {name=g25 lab=IP,IN pinnumber=1}
C {custom_devs/lab_wire3.sym} 500 280 0 0 {name=g26 lab=D0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 320 0 0 {name=g27 lab=CN,CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 780 340 0 0 {name=g28 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 300 0 0 {name=g29 lab=IP,IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 770 280 0 0 {name=g30 lab=D0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 390 280 0 0 {name=g31 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 260 0 0 {name=g32 lab=D pinnumber=1}
C {custom_devs/lab1_wire.sym} 510 260 0 0 {name=g33 lab=DN pinnumber=1}
C {custom_devs/ipin.sym} 170 330 0 0 {name=g34 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 170 270 0 0 {name=g35 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 170 360 0 0 {name=g36 lab=QP pinnumber=1}
C {custom_devs/opin.sym} 170 390 0 0 {name=g37 lab=QN pinnumber=1}
C {custom_devs/ipin.sym} 170 240 0 0 {name=g38 lab=D pinnumber=0}
C {custom_devs/ipin.sym} 170 210 0 0 {name=g39 lab=VDD,VSS pinnumber=0}
C {diglib28/sym/S2DIFF_1X2.sym} 1050 230 0 0 {name=S2D spiceprefix=X}
C {cstmdig28/sym/LTCHSN_6X1.sym} 520 230 0 0 {name=LO spiceprefix=X}
C {custom_devs/ipin.sym} 170 300 0 0 {name=g40 lab=D0 pinnumber=0}
C {cstmdig28/sym/LTCHSN_6X1.sym} 790 230 0 0 {name=L1 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 400 230 0 0 {name=INV_3 spiceprefix=X}
C {custom_devs/title.sym} 240 130 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/EXOR1_2X1.sym} 550 410 0 0 {name=EXOR}
C {custom_devs/lab_pin2.sym} 540 470 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 430 0 0 {\{name=g28 lab=DN pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 450 0 0 {\{name=g28 lab=L_1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 440 0 1 {\{name=g28 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 460 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 440 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 470 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 450 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 430 0 0 {\{name=g11 lab=E pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 770 420 0 0 {name=S2}
C {diglib28/sym/S2D2_1X2.sym} 770 510 0 0 {name=X1 spiceprefix=X circuit=async MODEL=DG_SNGL2DIFF_1X2}
C {custom_devs/lab_pin2.sym} 760 560 0 0 {name=g43 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 540 0 0 {name=g44 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 550 0 1 {\{name=g5 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 850 530 0 1 {\{name=g6 lab=IP pinnumber=1}
