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
N 490 570 510 570 {lab=INIT}
N 490 540 510 540 {lab=FRQ[33:0]}
N 490 600 510 600 {lab=CLK[1:4]}
N 490 510 510 510 {lab=VDD,VSS}
N 470 660 490 660 {lab=SIN[20:0]}
N 470 630 490 630 {lab=COS[20:0]}
N 470 690 490 690 {lab=QD_OUT[20:0]}
N 750 760 770 760 {lab=CLK[1:4]}
N 760 780 770 780 {lab=VDD,VSS}
N 750 740 770 740 {lab=INIT}
N 750 700 770 700 {lab=SNADDR[17:0]}
N 740 570 760 570 {lab=CLK[1]}
N 750 590 760 590 {lab=VDD,VSS}
N 740 550 760 550 {lab=INIT}
N 740 530 760 530 {lab=FRQ[33:0]}
N 920 530 940 530 {lab=SNADDR[17:0]}
N 920 550 940 550 {lab=CSADDR[17:0]}
N 750 720 770 720 {lab=CSADDR[17:0]}
N 950 700 970 700 {lab=COS[20:0]}
N 950 720 970 720 {lab=SIN[20:0]}
N 1320 580 1340 580 {lab=QD_OUT[20:0]}
N 1160 540 1180 540 {lab=COS[20:0]}
N 1170 600 1180 600 {lab=VDD,VSS}
N 1160 580 1180 580 {lab=CLK[4]}
N 1160 560 1180 560 {lab=SIN[20:0]}
C {custom_devs/lab1_pin.sym} 510 570 0 1 {name=g1 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 540 0 1 {name=g2 lab=FRQ[33:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 510 600 0 1 {name=g3 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 510 510 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 470 660 0 0 {name=g5 lab=SIN[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 470 630 0 0 {name=g6 lab=COS[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 470 690 0 0 {name=g7 lab=QD_OUT[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 760 0 0 {name=g8 lab=CLK[1:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 760 780 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 740 0 0 {name=g10 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 700 0 0 {name=g11 lab=SNADDR[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 570 0 0 {name=g12 lab=CLK[1] pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 590 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 550 0 0 {name=g14 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 530 0 0 {name=g15 lab=FRQ[33:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 530 0 1 {name=g16 lab=SNADDR[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 940 550 0 1 {name=g17 lab=CSADDR[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 750 720 0 0 {name=g18 lab=CSADDR[17:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 700 0 1 {name=g19 lab=COS[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 970 720 0 1 {name=g20 lab=SIN[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1340 580 0 1 {name=g21 lab=QD_OUT[20:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 540 0 0 {name=g22 lab=COS[20:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1170 600 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 580 0 0 {name=g24 lab=CLK[4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 560 0 0 {name=g25 lab=SIN[20:0] pinnumber=1}
C {custom_devs/ipin.sym} 490 570 0 0 {name=g26 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 490 600 0 0 {name=g27 lab=CLK[1:4] pinnumber=0}
C {custom_devs/ipin.sym} 490 510 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 490 540 0 0 {name=g29 lab=FRQ[33:0] pinnumber=0}
C {custom_devs/opin.sym} 490 660 0 0 {name=g30 lab=SIN[20:0] pinnumber=1}
C {custom_devs/opin.sym} 490 630 0 0 {name=g31 lab=COS[20:0] pinnumber=1}
C {custom_devs/opin.sym} 490 690 0 0 {name=g32 lab=QD_OUT[20:0] pinnumber=1}
C {km_lib/sym/KM_QDACCUM6.sym} 760 500 0 0 {name=ACCM0 spiceprefix=X}
C {km_lib/sym/KM_QD_GNRT6B.sym} 770 670 0 0 {name=QD_GNRT spiceprefix=X}
C {km_lib/sym/QD_BUS21.sym} 1180 510 0 0 {name=QDBS spiceprefix=X}
C {custom_devs/title.sym} 530 430 0 0 {name=l1 author="Kenneth Martin"}
