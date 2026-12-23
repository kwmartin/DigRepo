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
N 340 180 360 180 {lab=VDD,VSS}
N 320 270 340 270 {lab=DATA_[5:0]}
N 340 210 360 210 {lab=K[3:0]}
N 340 240 360 240 {lab=IN_[7:0]_[5:0]}
N 670 350 690 350 {lab=ADDR_[7:0]}
N 680 390 690 390 {lab=VDD,VSS}
N 670 370 690 370 {lab=IN_[7:0]_0}
N 870 350 890 350 {lab=DATA_[0]}
N 870 460 890 460 {lab=DATA_[1]}
N 670 480 690 480 {lab=IN_[7:0]_1}
N 680 500 690 500 {lab=VDD,VSS}
N 670 460 690 460 {lab=ADDR_[7:0]}
N 870 570 890 570 {lab=DATA_[2]}
N 670 590 690 590 {lab=IN_[7:0]_2}
N 680 610 690 610 {lab=VDD,VSS}
N 670 570 690 570 {lab=ADDR_[7:0]}
N 870 680 890 680 {lab=DATA_[3]}
N 670 700 690 700 {lab=IN_[7:0]_3}
N 680 720 690 720 {lab=VDD,VSS}
N 670 680 690 680 {lab=ADDR_[7:0]}
N 870 900 890 900 {lab=DATA_[5]}
N 670 920 690 920 {lab=IN_[7:0]_5}
N 680 940 690 940 {lab=VDD,VSS}
N 670 900 690 900 {lab=ADDR_[7:0]}
N 870 790 890 790 {lab=DATA_[4]}
N 670 810 690 810 {lab=IN_[7:0]_4}
N 680 830 690 830 {lab=VDD,VSS}
N 670 790 690 790 {lab=ADDR_[7:0]}
N 880 220 900 220 {lab=K[3:0]}
N 890 240 900 240 {lab=VDD,VSS}
N 1020 220 1300 220 {lab=SLCT[7:0]}
N 1360 220 1380 220 {lab=ADDR_[7:0]}
N 1290 240 1300 240 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 360 180 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 320 270 0 0 {name=g2 lab=DATA_[5:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 210 0 1 {name=g3 lab=K[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 360 240 0 1 {name=g4 lab=IN_[7:0]_[5:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 350 0 0 {name=g5 lab=ADDR_[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 390 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 370 0 0 {name=g7 lab=IN_[7:0]_0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 350 0 1 {name=g8 lab=DATA_[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 460 0 1 {name=g9 lab=DATA_[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 480 0 0 {name=g10 lab=IN_[7:0]_1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 500 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 460 0 0 {name=g12 lab=ADDR_[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 570 0 1 {name=g13 lab=DATA_[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 590 0 0 {name=g14 lab=IN_[7:0]_2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 610 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 570 0 0 {name=g16 lab=ADDR_[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 680 0 1 {name=g17 lab=DATA_[3] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 700 0 0 {name=g18 lab=IN_[7:0]_3 pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 720 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 680 0 0 {name=g20 lab=ADDR_[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 900 0 1 {name=g21 lab=DATA_[5] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 920 0 0 {name=g22 lab=IN_[7:0]_5 pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 940 0 0 {name=g23 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 900 0 0 {name=g24 lab=ADDR_[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 890 790 0 1 {name=g25 lab=DATA_[4] pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 810 0 0 {name=g26 lab=IN_[7:0]_4 pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 830 0 0 {name=g27 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 790 0 0 {name=g28 lab=ADDR_[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 220 0 0 {name=g29 lab=K[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 890 240 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 1160 220 0 0 {name=g31 lab=SLCT[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1380 220 0 1 {name=g32 lab=ADDR_[7:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1290 240 0 0 {name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 340 100 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 340 270 0 0 {name=g34 lab=DATA_[5:0] pinnumber=1}
C {custom_devs/ipin.sym} 340 180 0 0 {name=g35 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 340 210 0 0 {name=g36 lab=K[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 340 240 0 0 {name=g37 lab=IN_[7:0]_[5:0] pinnumber=0}
C {km_lib/sym/KM_MX_8X1.sym} 690 320 0 0 {name=MUX_0 spiceprefix=X}
C {km_lib/sym/KM_MX_8X1.sym} 690 430 0 0 {name=MUX_1 spiceprefix=X}
C {km_lib/sym/KM_MX_8X1.sym} 690 540 0 0 {name=MUX_2 spiceprefix=X}
C {km_lib/sym/KM_MX_8X1.sym} 690 650 0 0 {name=MUX_3 spiceprefix=X}
C {km_lib/sym/KM_MX_8X1.sym} 690 870 0 0 {name=MUX_5 spiceprefix=X}
C {km_lib/sym/KM_MX_8X1.sym} 690 760 0 0 {name=MUX_4 spiceprefix=X}
C {km_lib/sym/KM_MLT_DCDR.sym} 900 190 0 0 {name=DECA spiceprefix=X}
C {diglib28/sym/BUF40_1X1.sym} 1300 190 0 0 {name=BUF[7:0] spiceprefix=X}
