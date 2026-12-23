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
N 700 690 720 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 720 690 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 700 750 720 750 {lab=B}
C {custom_devs/lab1_pin.sym} 720 750 0 1 {name=g2 lab=B pinnumber=1}
N 700 720 720 720 {lab=A}
C {custom_devs/lab1_pin.sym} 720 720 0 1 {name=g3 lab=A pinnumber=1}
N 680 780 700 780 {lab=OUT}
C {custom_devs/lab1_pin.sym} 680 780 0 0 {name=g4 lab=OUT pinnumber=1}
N 910 740 930 740 {lab=B}
C {custom_devs/lab1_pin.sym} 910 740 0 0 {name=g5 lab=B pinnumber=1}
N 1150 730 1170 730 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1170 730 0 1 {name=g6 lab=OUT pinnumber=1}
N 1080 750 1090 750 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1080 780 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
N 920 760 930 760 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 920 760 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
N 910 720 930 720 {lab=A}
C {custom_devs/lab1_pin.sym} 910 720 0 0 {name=g9 lab=A pinnumber=1}
N 990 730 1090 730 {lab=N0}
C {custom_devs/lab1_wire.sym} 1040 730 0 0 {name=g10 lab=N0 pinnumber=1}
C {devices/title.sym} 770 610 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 700 690 0 0 {name=g11 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 700 720 0 0 {name=g12 lab=A pinnumber=0}
C {devices/ipin.sym} 700 750 0 0 {name=g13 lab=B pinnumber=0}
C {devices/opin.sym} 700 780 0 0 {name=g14 lab=OUT pinnumber=1}
C {diglib28/sym/NAND2_2X1.sym} 930 700 0 0 {name=NAND spiceprefix=X}
C {diglib28/sym/INV4_1X1.sym} 1090 700 0 0 {name=INV spiceprefix=X}
N 1080 750 1080 780 {lab=VDD,VSS}
