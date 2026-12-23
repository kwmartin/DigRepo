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
N 540 740 560 740 {lab=D}
C {custom_devs/lab1_pin.sym} 560 740 0 1 {name=g1 lab=D pinnumber=1}
N 540 770 560 770 {lab=RST}
C {custom_devs/lab1_pin.sym} 560 770 0 1 {name=g2 lab=RST pinnumber=1}
N 540 800 560 800 {lab=CLKP}
C {custom_devs/lab1_pin.sym} 560 800 0 1 {name=g3 lab=CLKP pinnumber=1}
N 540 710 560 710 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 560 710 0 1 {name=g4 lab=VDD,VSS pinnumber=1}
N 1130 760 1150 760 {lab=RST}
C {custom_devs/lab1_pin.sym} 1130 760 0 0 {name=g5 lab=RST pinnumber=1}
N 850 740 1150 740 {lab=MID}
C {custom_devs/lab1_wire.sym} 1000 740 0 0 {name=g6 lab=MID pinnumber=1}
N 760 730 770 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 760 730 0 0 {name=g7 lab=VDD,VSS pinnumber=1}
N 750 740 770 740 {lab=D}
C {custom_devs/lab1_pin.sym} 750 740 0 0 {name=g8 lab=D pinnumber=1}
N 750 760 770 760 {lab=RST}
C {custom_devs/lab1_pin.sym} 750 760 0 0 {name=g9 lab=RST pinnumber=1}
N 750 780 770 780 {lab=CP}
C {custom_devs/lab1_pin.sym} 750 780 0 0 {name=g10 lab=CP pinnumber=1}
N 750 800 770 800 {lab=CN}
C {custom_devs/lab1_pin.sym} 750 800 0 0 {name=g11 lab=CN pinnumber=1}
N 1130 780 1150 780 {lab=CN}
C {custom_devs/lab1_pin.sym} 1130 780 0 0 {name=g12 lab=CN pinnumber=1}
N 1130 800 1150 800 {lab=CP}
C {custom_devs/lab1_pin.sym} 1130 800 0 0 {name=g13 lab=CP pinnumber=1}
N 1140 730 1150 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1140 730 0 0 {name=g14 lab=VDD,VSS pinnumber=1}
N 1050 940 1060 940 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1050 940 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 1160 980 1160 960 {lab=CP}
N 1120 960 1160 960 {lab=CP}
C {custom_devs/lab1_pin.sym} 1160 980 0 1 {name=g16 lab=CP pinnumber=1}
N 810 940 820 940 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 810 940 0 0 {name=g17 lab=VDD,VSS pinnumber=1}
N 800 960 820 960 {lab=CLKP}
C {custom_devs/lab1_pin.sym} 800 960 0 0 {name=g18 lab=CLKP pinnumber=1}
N 880 960 920 960 {lab=CN}
N 920 980 920 960 {lab=CN}
C {custom_devs/lab1_pin.sym} 920 980 0 1 {name=g19 lab=CN pinnumber=1}
N 1230 740 1250 740 {lab=Q}
C {custom_devs/lab1_pin.sym} 1250 740 0 1 {name=g20 lab=Q pinnumber=1}
N 540 830 560 830 {lab=CLKN}
C {custom_devs/lab1_pin.sym} 560 830 0 1 {name=g21 lab=CLKN pinnumber=1}
N 1040 960 1060 960 {lab=CLKN}
C {custom_devs/lab1_pin.sym} 1040 960 0 0 {name=g22 lab=CLKN pinnumber=1}
N 520 860 540 860 {lab=Q}
C {custom_devs/lab1_pin.sym} 520 860 0 0 {name=g23 lab=Q pinnumber=1}
C {devices/title.sym} 610 630 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 540 740 0 0 {name=g24 lab=D pinnumber=0}
C {devices/ipin.sym} 540 770 0 0 {name=g25 lab=RST pinnumber=0}
C {devices/ipin.sym} 540 800 0 0 {name=g26 lab=CLKP pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 820 930 0 0 {name=INV_1 spiceprefix=X}
C {diglib28/sym/LATCH_R_4X1.sym} 770 720 0 0 {name=LTCH_R_1 spiceprefix=X}
C {diglib28/sym/LATCH_R_4X1.sym} 1150 720 0 0 {name=LTCH_R_2 spiceprefix=X}
C {diglib28/sym/INV2_1X1.sym} 1060 930 0 0 {name=INV_2 spiceprefix=X}
C {devices/ipin.sym} 540 830 0 0 {name=g27 lab=CLKN pinnumber=0}
C {devices/ipin.sym} 540 710 0 0 {name=g28 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 540 860 0 0 {name=g29 lab=Q pinnumber=1}
