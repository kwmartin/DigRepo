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
N 510 260 540 260 {lab=D}
N 560 210 560 230 {lab=L}
N 530 300 540 300 {lab=VDD,VSS}
N 1030 290 1040 290 {lab=VDD,VSS}
N 810 550 820 550 {lab=VDD,VSS}
N 880 440 900 440 {lab=CN}
N 880 420 900 420 {lab=CP}
N 810 450 820 450 {lab=VDD,VSS}
N 800 430 820 430 {lab=CLK}
N 800 530 820 530 {lab=D}
N 520 400 540 400 {lab=D0}
N 520 420 540 420 {lab=L1}
N 530 440 540 440 {lab=VDD,VSS}
N 620 410 640 410 {lab=E}
N 800 410 820 410 {lab=E}
N 380 300 390 300 {lab=VDD,VSS}
N 370 280 390 280 {lab=L1}
N 450 280 540 280 {lab=L1N}
N 960 270 1040 270 {lab=L1}
N 1100 260 1120 260 {lab=QN}
N 1100 280 1120 280 {lab=QP}
N 880 530 900 530 {lab=DB}
N 80 230 100 230 {lab=QP}
N 80 260 100 260 {lab=QN}
N 90 70 110 70 {lab=L}
N 90 100 110 100 {lab=D}
N 90 130 110 130 {lab=R}
N 90 160 110 160 {lab=CLK}
N 90 190 110 190 {lab=VDD,VSS}
N 670 350 680 350 {lab=VDD,VSS}
N 660 330 680 330 {lab=CP,CN}
N 660 310 680 310 {lab=IP,IN}
N 660 290 680 290 {lab=DB}
N 840 330 860 330 {lab=CN,CP}
N 850 350 860 350 {lab=VDD,VSS}
N 840 310 860 310 {lab=IP,IN}
N 840 290 860 290 {lab=DB}
N 880 620 900 620 {lab=IN}
N 880 600 900 600 {lab=IP}
N 810 630 820 630 {lab=VDD,VSS}
N 800 610 820 610 {lab=R}
N 610 270 680 270 {lab=D0}
N 780 270 860 270 {lab=L0}
C {custom_devs/lab1_pin.sym} 80 260 0 0 {\{name=g2 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 110 130 0 1 {\{name=g3 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 110 160 0 1 {\{name=g4 lab=CLK pinnumber=1}
C {custom_devs/lab1_wire.sym} 1000 270 0 0 {\{name=g6 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 110 190 0 1 {\{name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 635 270 0 0 {\{name=g10 lab=D0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 260 0 1 {\{name=g15 lab=QN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 280 0 1 {\{name=g16 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 260 0 0 {\{name=g20 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 560 210 0 1 {\{name=g22 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 110 70 0 1 {\{name=g23 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 110 100 0 1 {\{name=g24 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 300 0 0 {\{name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 290 0 0 {\{name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 530 0 1 {\{name=g31 lab=DB pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 530 0 0 {\{name=g32 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 810 550 0 0 {\{name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 80 230 0 0 {\{name=g34 lab=QP pinnumber=1}
C {custom_devs/title.sym} 380 90 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 90 190 0 0 {\{name=g35 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 100 260 0 0 {\{name=g37 lab=QN pinnumber=1}
C {custom_devs/ipin.sym} 90 130 0 0 {\{name=g38 lab=R pinnumber=0}
C {custom_devs/ipin.sym} 90 160 0 0 {\{name=g39 lab=CLK pinnumber=0}
C {diglib28/sym/S2DIFF_1X2.sym} 1040 240 0 0 {name=S2D}
C {diglib28/sym/MXN1_3X1.sym} 540 230 0 0 {name=MXN}
C {custom_devs/ipin.sym} 90 70 0 0 {\{name=g40 lab=L pinnumber=0}
C {custom_devs/ipin.sym} 90 100 0 0 {\{name=g41 lab=D pinnumber=0}
C {diglib28/sym/BUF2_1X1.sym} 820 500 0 0 {name=BFR1}
C {custom_devs/opin.sym} 100 230 0 0 {\{name=g42 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 440 0 1 {\{name=g5 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 420 0 1 {\{name=g6 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 810 450 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 820 400 0 0 {name=S1}
C {custom_devs/lab1_pin.sym} 800 430 0 0 {\{name=g11 lab=CLK pinnumber=1}
C {diglib28/sym/EXOR1_2X1.sym} 540 380 0 0 {name=EXOR}
C {custom_devs/lab1_pin.sym} 520 400 0 0 {\{name=g301 lab=D0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 420 0 0 {\{name=g302 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 440 0 0 {\{name=g303 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 410 0 1 {\{name=g304 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 410 0 0 {\{name=g305 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 280 0 0 {\{name=g32 lab=L1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 380 300 0 0 {\{name=g33 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 390 250 0 0 {name=RINV1}
C {custom_devs/lab1_wire.sym} 475 280 0 0 {\{name=g10 lab=L1N pinnumber=1}
C {custom_devs/lab1_wire.sym} 815 270 0 0 {name=g17 lab=L0 pinnumber=1}
C {custom_devs/lab_pin2.sym} 670 350 0 0 {name=g36 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 330 0 0 {name=g37 lab=CP,CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 310 0 0 {name=g41 lab=IP,IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 290 0 0 {name=g42 lab=DB pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 330 0 0 {name=g43 lab=CN,CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 850 350 0 0 {name=g44 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 310 0 0 {name=g45 lab=IP,IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 290 0 0 {name=g46 lab=DB pinnumber=1}
C {cstmdig28/sym/LTCHSN_6X1.sym} 680 240 0 0 {name=L_0}
C {cstmdig28/sym/LTCHSN_6X1.sym} 860 240 0 0 {name=L_1}
C {custom_devs/lab1_pin.sym} 900 620 0 1 {\{name=g5 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 900 600 0 1 {\{name=g6 lab=IP pinnumber=1}
C {custom_devs/lab_pin2.sym} 810 630 0 0 {\{name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/S2DIFF_1X2.sym} 820 580 0 0 {name=S2}
C {custom_devs/lab1_pin.sym} 800 610 0 0 {\{name=g11 lab=R pinnumber=1}
