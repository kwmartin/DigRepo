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
N 470 200 490 200 {lab=FRQ[33:0]}
N 460 240 490 240 {lab=CLK}
N 480 260 490 260 {lab=VDD,VSS}
N 460 220 490 220 {lab=INIT}
N 640 210 660 210 {lab=RL_[17:0]}
N 640 230 660 230 {lab=QD_[17:0]}
N 1190 260 1210 260 {lab=QD_OUT[15:0]}
N 910 260 930 260 {lab=CLK}
N 920 280 930 280 {lab=VDD,VSS}
N 910 240 930 240 {lab=OQ[15:0]}
N 910 220 930 220 {lab=OR[15:0]}
N 470 360 490 360 {lab=RL_[17:0]}
N 470 380 490 380 {lab=QD_[17:0]}
N 480 440 490 440 {lab=VDD,VSS}
N 470 420 490 420 {lab=CLK}
N 470 400 490 400 {lab=INIT}
N 630 360 650 360 {lab=OR[15:0]}
N 630 380 650 380 {lab=OQ[15:0]}
N 150 190 170 190 {lab=INIT}
N 150 160 170 160 {lab=FRQ[33:0]}
N 150 220 170 220 {lab=CLK}
N 150 130 170 130 {lab=VDD,VSS}
N 140 320 160 320 {lab=OQ[15:0]}
N 140 290 160 290 {lab=OR[15:0]}
N 140 350 160 350 {lab=QD_OUT[15:0]}
N 1070 260 1190 260 {lab=QD_OUT[15:0]}
C {custom_devs/lab1_pin.sym} 470 200 0 0 {name=g1 lab=FRQ[33:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 240 0 0 {name=g2 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 480 260 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 220 0 0 {name=g4 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 210 0 1 {name=g5 lab=RL_[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 660 230 0 1 {name=g6 lab=QD_[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1210 260 0 1 {name=g7 lab=QD_OUT[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 260 0 0 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 920 280 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 240 0 0 {name=g10 lab=OQ[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 220 0 0 {name=g11 lab=OR[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 470 360 0 0 {name=g12 lab=RL_[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 470 380 0 0 {name=g13 lab=QD_[17:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 480 440 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 470 420 0 0 {name=g15 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 470 400 0 0 {name=g16 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 360 0 1 {name=g17 lab=OR[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 380 0 1 {name=g18 lab=OQ[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 190 0 1 {name=g19 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 160 0 1 {name=g20 lab=FRQ[33:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 220 0 1 {name=g21 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 170 130 0 1 {name=g22 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 320 0 0 {name=g23 lab=OQ[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 290 0 0 {name=g24 lab=OR[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 350 0 0 {name=g25 lab=QD_OUT[15:0] pinnumber=1}
C {custom_devs/title.sym} 190 60 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/QD_BUS16.sym} 930 190 0 0 {name=BS16 spiceprefix=X}
C {custom_devs/ipin.sym} 150 190 0 0 {name=g26 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 150 220 0 0 {name=g27 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 150 130 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 150 160 0 0 {name=g29 lab=FRQ[33:0] pinnumber=0}
C {custom_devs/opin.sym} 160 320 0 0 {name=g30 lab=OQ[15:0] pinnumber=1}
C {custom_devs/opin.sym} 160 290 0 0 {name=g31 lab=OR[15:0] pinnumber=1}
C {custom_devs/opin.sym} 160 350 0 0 {name=g32 lab=QD_OUT[15:0] pinnumber=1}
C {km_lib/sym/M1M_QD_GNRT5.sym} 490 330 0 0 {name=QD_GNRT}
C {km_lib/sym/M1M_QDACCUM5.sym} 490 170 0 0 {name=ACCM0}
