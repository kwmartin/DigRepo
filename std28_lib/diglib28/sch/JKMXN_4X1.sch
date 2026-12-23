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
N 710 540 730 540 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 730 540 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 710 570 730 570 {lab=J}
C {custom_devs/lab1_pin.sym} 730 570 0 1 {name=g2 lab=J pinnumber=1}
N 710 600 730 600 {lab=K}
C {custom_devs/lab1_pin.sym} 730 600 0 1 {name=g3 lab=K pinnumber=1}
N 710 630 730 630 {lab=QP}
C {custom_devs/lab1_pin.sym} 730 630 0 1 {name=g4 lab=QP pinnumber=1}
N 710 660 730 660 {lab=QN}
C {custom_devs/lab1_pin.sym} 730 660 0 1 {name=g5 lab=QN pinnumber=1}
N 690 690 710 690 {lab=OUT}
C {custom_devs/lab1_pin.sym} 690 690 0 0 {name=g6 lab=OUT pinnumber=1}
N 1190 960 1290 960 {lab=OUT}
N 1200 660 1290 660 {lab=OUT}
N 1290 660 1310 660 {lab=OUT}
N 1290 960 1290 660 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1310 660 0 1 {name=g7 lab=OUT pinnumber=1}
N 1000 960 1030 960 {lab=N399}
N 1030 990 1030 960 {lab=N399}
N 1030 930 1050 930 {lab=N399}
N 1030 960 1030 930 {lab=N399}
N 1030 990 1050 990 {lab=N399}
C {custom_devs/lab_wire2.sym} 1005 960 0 0 {name=g8 lab=N399 pinnumber=1}
N 1040 1050 1050 1050 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1040 1050 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
N 1130 1080 1130 1060 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1130 1080 0 1 {name=g10 lab=VSS pinnumber=1}
N 1190 1010 1210 1010 {lab=N3}
C {custom_devs/lab1_pin.sym} 1210 1010 0 1 {name=g11 lab=N3 pinnumber=1}
N 1030 1030 1050 1030 {lab=QP}
C {custom_devs/lab1_pin.sym} 1030 1030 0 0 {name=g12 lab=QP pinnumber=1}
N 1190 910 1210 910 {lab=N4}
C {custom_devs/lab1_pin.sym} 1210 910 0 1 {name=g13 lab=N4 pinnumber=1}
N 1130 860 1130 840 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1130 840 0 1 {name=g14 lab=VDD pinnumber=1}
N 1030 890 1050 890 {lab=QN}
C {custom_devs/lab1_pin.sym} 1030 890 0 0 {name=g15 lab=QN pinnumber=1}
N 1040 730 1060 730 {lab=QN}
C {custom_devs/lab1_pin.sym} 1040 730 0 0 {name=g16 lab=QN pinnumber=1}
N 1040 590 1060 590 {lab=QP}
C {custom_devs/lab1_pin.sym} 1040 590 0 0 {name=g17 lab=QP pinnumber=1}
N 1200 710 1220 710 {lab=N1}
C {custom_devs/lab1_pin.sym} 1220 710 0 1 {name=g18 lab=N1 pinnumber=1}
N 1140 780 1140 760 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1140 780 0 1 {name=g19 lab=VSS pinnumber=1}
N 1140 560 1140 540 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1140 540 0 1 {name=g20 lab=VDD pinnumber=1}
N 1200 610 1220 610 {lab=N2}
C {custom_devs/lab1_pin.sym} 1220 610 0 1 {name=g21 lab=N2 pinnumber=1}
N 1050 750 1060 750 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1050 750 0 0 {name=g22 lab=VDD,VSS pinnumber=1}
N 1040 630 1060 630 {lab=J}
N 1040 660 1040 630 {lab=J}
N 1040 690 1040 660 {lab=J}
N 1040 690 1060 690 {lab=J}
N 1020 660 1040 660 {lab=J}
C {custom_devs/lab1_pin.sym} 1020 660 0 0 {name=g23 lab=J pinnumber=1}
N 930 980 940 980 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 930 980 0 0 {name=g24 lab=VDD,VSS pinnumber=1}
N 920 960 940 960 {lab=K}
C {custom_devs/lab1_pin.sym} 920 960 0 0 {name=g25 lab=K pinnumber=1}
C {devices/title.sym} 780 460 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 710 570 0 0 {name=g26 lab=J pinnumber=0}
C {devices/ipin.sym} 710 540 0 0 {name=g27 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 710 600 0 0 {name=g28 lab=K pinnumber=0}
C {devices/ipin.sym} 710 630 0 0 {name=g29 lab=QP pinnumber=0}
C {devices/ipin.sym} 710 660 0 0 {name=g30 lab=QN pinnumber=0}
C {devices/opin.sym} 710 690 0 0 {name=g31 lab=OUT pinnumber=1}
C {diglib28/sym/INV1_1X1.sym} 940 930 0 0 {name=INV_1 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 1050 860 0 0 {name=TAR1 spiceprefix=X}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 1060 560 0 0 {name=TARY0 spiceprefix=X}
