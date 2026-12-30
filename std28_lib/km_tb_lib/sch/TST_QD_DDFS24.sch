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
N 400 190 410 190 {lab=VDD,VSS}
N 390 170 410 170 {lab=CLK}
N 540 190 550 190 {lab=VDD,VSS}
N 680 190 690 190 {lab=VDD,VSS}
N 820 190 830 190 {lab=VDD,VSS}
N 960 190 970 190 {lab=VDD,VSS}
N 1100 190 1110 190 {lab=VDD,VSS}
N 470 170 550 170 {lab=CLK[1]}
N 610 170 690 170 {lab=CLK[2]}
N 750 170 830 170 {lab=CLK[3]}
N 890 170 970 170 {lab=CLK[4]}
N 1030 170 1110 170 {lab=CLK[5]}
N 1170 170 1190 170 {lab=CLK_6}
N 740 280 760 280 {lab=COS[20:0]}
N 750 320 760 320 {lab=VDD,VSS}
N 740 300 760 300 {lab=CLK[4]}
N 900 300 920 300 {lab=DATA[20:0]}
N 750 440 760 440 {lab=VDD,VSS}
N 740 420 760 420 {lab=CLK[4]}
N 900 420 920 420 {lab=DATB[20:0]}
N 740 400 760 400 {lab=SIN[20:0]}
N 1130 290 1150 290 {lab=COS[20:1]}
N 1130 310 1150 310 {lab=CLK}
N 1130 410 1150 410 {lab=CLK}
N 1130 390 1150 390 {lab=SIN[20:1]}
N 330 330 350 330 {lab=CLK[1:4]}
N 340 350 350 350 {lab=VDD,VSS}
N 330 310 350 310 {lab=INIT}
N 330 290 350 290 {lab=FRQ[33:0]}
N 530 290 550 290 {lab=COS[20:0]}
N 530 310 550 310 {lab=SIN[20:0]}
N 540 190 540 220 {lab=VDD,VSS}
N 680 190 680 220 {lab=VDD,VSS}
N 820 190 820 220 {lab=VDD,VSS}
N 960 190 960 220 {lab=VDD,VSS}
N 1100 190 1100 220 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 400 190 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 170 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 540 220 0 1 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 220 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 820 220 0 1 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 960 220 0 1 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1100 220 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 520 170 0 0 {name=g8 lab=CLK[1] pinnumber=1}
C {custom_devs/lab1_wire.sym} 660 170 0 0 {name=g9 lab=CLK[2] pinnumber=1}
C {custom_devs/lab1_wire.sym} 800 170 0 0 {name=g10 lab=CLK[3] pinnumber=1}
C {custom_devs/lab1_wire.sym} 940 170 0 0 {name=g11 lab=CLK[4] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1080 170 0 0 {name=g12 lab=CLK[5] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 170 0 1 {name=g13 lab=CLK_6 pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 280 0 0 {name=g14 lab=COS[20:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 320 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 300 0 0 {name=g16 lab=CLK[4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 300 0 1 {name=g17 lab=DATA[20:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 440 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 420 0 0 {name=g19 lab=CLK[4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 920 420 0 1 {name=g20 lab=DATB[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 400 0 0 {name=g21 lab=SIN[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 290 0 0 {name=g22 lab=COS[20:1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 310 0 0 {name=g23 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 410 0 0 {name=g24 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 390 0 0 {name=g25 lab=SIN[20:1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 330 0 0 {name=g26 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 340 350 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 310 0 0 {name=g28 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 330 290 0 0 {name=g29 lab=FRQ[33:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 290 0 1 {name=g30 lab=COS[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 550 310 0 1 {name=g31 lab=SIN[20:0] pinnumber=1}
C {diglib28/sym/BUF20_1X1.sym} 410 140 0 0 {name=BUF_0 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 1110 140 0 0 {name=BUF_1 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 970 140 0 0 {name=BUF_2 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 690 140 0 0 {name=BUF_3 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 550 140 0 0 {name=BUF_4 spiceprefix=X}
C {diglib28/sym/BUF20_1X1.sym} 830 140 0 0 {name=BUF_5 spiceprefix=X}
C {km_lib/sym/OUT_BUS21.sym} 760 250 0 0 {name=RL_BS spiceprefix=X}
C {km_lib/sym/OUT_BUS21.sym} 760 370 0 0 {name=QD_BS spiceprefix=X}
C {km_lib/sym/CONCAT20.sym} 1150 360 0 0 {name=SN spiceprefix=X}
C {km_lib/sym/CONCAT20.sym} 1150 260 0 0 {name=CS spiceprefix=X}
C {km_lib/sym/KM_QD_DDFS6B.sym} 350 260 0 0 {name=QD_DDFS spiceprefix=X}
C {custom_devs/ipin.sym} 120 160 0 0 {name=p1 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 120 190 0 0 {name=p2 lab=FRQ[33:0] pinnumber=0}
C {custom_devs/ipin.sym} 120 220 0 0 {name=p3 lab=INIT pinnumber=0}
C {custom_devs/opin.sym} 120 280 0 0 {name=p4 lab=CLK_6 pinnumber=1}
C {custom_devs/opin.sym} 120 310 0 0 {name=p5 lab=DATA[20:0] pinnumber=1}
C {custom_devs/opin.sym} 120 340 0 0 {name=p6 lab=DATB[20:0] pinnumber=1}
C {custom_devs/ipin.sym} 120 250 0 0 {name=p8 lab=VDD,VSS pinnumber=0}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
