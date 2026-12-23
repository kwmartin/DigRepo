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
N 850 740 870 740 {lab=GN1}
C {custom_devs/lab1_pin.sym} 870 740 0 1 {name=g1 lab=GN1 pinnumber=1}
N 850 770 870 770 {lab=GN2}
C {custom_devs/lab1_pin.sym} 870 770 0 1 {name=g2 lab=GN2 pinnumber=1}
N 1050 830 1050 810 {lab=SN2}
N 1050 810 1050 790 {lab=SN2}
N 1050 810 1070 810 {lab=SN2}
C {custom_devs/lab1_pin.sym} 1070 810 0 1 {name=g3 lab=SN2 pinnumber=1}
N 1060 870 1070 870 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1070 870 0 1 {name=g4 lab=VSS pinnumber=1}
N 1060 770 1070 770 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1070 770 0 1 {name=g5 lab=VSS pinnumber=1}
N 1050 910 1050 890 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1050 910 0 1 {name=g6 lab=VSS pinnumber=1}
N 990 860 1010 860 {lab=GN1}
C {custom_devs/lab1_pin.sym} 990 860 0 0 {name=g7 lab=GN1 pinnumber=1}
N 990 760 1010 760 {lab=GN2}
C {custom_devs/lab1_pin.sym} 990 760 0 0 {name=g8 lab=GN2 pinnumber=1}
N 830 800 850 800 {lab=SN2}
C {custom_devs/lab1_pin.sym} 830 800 0 0 {name=g9 lab=SN2 pinnumber=1}
N 850 710 870 710 {lab=VSS}
C {custom_devs/lab_pin2.sym} 870 710 0 1 {name=g10 lab=VSS pinnumber=1}
N 1050 730 1050 710 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1050 710 0 1 {name=g11 lab=VSS pinnumber=1}
C {custom_devs/title.sym} 950 630 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 850 740 0 0 {name=g12 lab=GN1 pinnumber=0}
C {custom_devs/ipin.sym} 850 770 0 0 {name=g13 lab=GN2 pinnumber=0}
C {spice/sym/NMOS.sym} 1010 730 0 0 {name=MN2 spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 1010 830 0 0 {name=MN1 spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {custom_devs/iopin.sym} 850 800 0 0 {name=g14 lab=SN2 pinnumber=1}
C {custom_devs/ipin.sym} 850 710 0 0 {name=g15 lab=VSS pinnumber=0}
