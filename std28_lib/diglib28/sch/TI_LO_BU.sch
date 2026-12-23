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
N 750 700 770 700 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 770 700 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 730 730 750 730 {lab=OUT}
C {custom_devs/lab1_pin.sym} 730 730 0 0 {name=g2 lab=OUT pinnumber=1}
N 930 780 950 780 {lab=GN}
N 1100 910 1120 910 {lab=GN}
N 1100 950 1120 950 {lab=GN}
N 1100 950 1100 910 {lab=GN}
N 1090 760 1100 760 {lab=GN}
N 1100 910 1100 760 {lab=GN}
N 930 910 930 780 {lab=GN}
N 930 740 950 740 {lab=GN}
N 930 780 930 740 {lab=GN}
N 930 910 1100 910 {lab=GN}
C {custom_devs/lab1_pin.sym} 1100 930 0 1 {name=g3 lab=GN pinnumber=1}
N 930 720 950 720 {lab=VDD}
C {custom_devs/lab_pin2.sym} 930 720 0 0 {name=g4 lab=VDD pinnumber=1}
N 1260 930 1280 930 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1280 930 0 1 {name=g5 lab=OUT pinnumber=1}
N 1100 970 1120 970 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1100 970 0 0 {name=g6 lab=VSS pinnumber=1}
C {devices/title.sym} 820 620 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 750 700 0 0 {name=g7 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 750 730 0 0 {name=g8 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_2N.sym} 1120 880 0 0 {name=TARYN spiceprefix=X}
C {km_lib/sym/KM_TRN_2P.sym} 950 710 0 0 {name=TARY2 spiceprefix=X}
