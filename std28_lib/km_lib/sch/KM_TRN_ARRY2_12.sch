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
N 830 880 850 880 {lab=O}
C {custom_devs/lab1_pin.sym} 830 880 0 0 {name=g1 lab=O pinnumber=1}
N 1120 740 1130 740 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1130 740 0 1 {name=g2 lab=VDDA pinnumber=1}
N 1110 1020 1110 990 {lab=N1358}
C {custom_devs/lab1_pin.sym} 1110 1005 0 1 {name=g3 lab=N1358 pinnumber=1}
N 1120 1060 1130 1060 {lab=VSSA}
C {custom_devs/lab_pin2.sym} 1130 1060 0 1 {name=g4 lab=VSSA pinnumber=1}
N 1120 970 1130 970 {lab=VSSA}
C {custom_devs/lab_pin2.sym} 1130 970 0 1 {name=g5 lab=VSSA pinnumber=1}
N 1120 830 1130 830 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1130 830 0 1 {name=g6 lab=VDDA pinnumber=1}
N 1110 1100 1110 1080 {lab=SN1}
C {custom_devs/lab1_pin.sym} 1110 1100 0 1 {name=g7 lab=SN1 pinnumber=1}
N 1110 810 1110 780 {lab=N1363}
C {custom_devs/lab1_pin.sym} 1110 795 0 1 {name=g8 lab=N1363 pinnumber=1}
N 1110 720 1110 700 {lab=SP1}
C {custom_devs/lab1_pin.sym} 1110 700 0 1 {name=g9 lab=SP1 pinnumber=1}
N 1110 900 1110 870 {lab=O}
N 1110 900 1130 900 {lab=O}
N 1110 930 1110 900 {lab=O}
C {custom_devs/lab1_pin.sym} 1130 900 0 1 {name=g10 lab=O pinnumber=1}
N 1050 750 1070 750 {lab=GP1}
C {custom_devs/lab1_pin.sym} 1050 750 0 0 {name=g11 lab=GP1 pinnumber=1}
N 1050 1050 1070 1050 {lab=GN1}
C {custom_devs/lab1_pin.sym} 1050 1050 0 0 {name=g12 lab=GN1 pinnumber=1}
N 1050 960 1070 960 {lab=GN2}
C {custom_devs/lab1_pin.sym} 1050 960 0 0 {name=g13 lab=GN2 pinnumber=1}
N 1050 840 1070 840 {lab=GP2}
C {custom_devs/lab1_pin.sym} 1050 840 0 0 {name=g14 lab=GP2 pinnumber=1}
N 850 700 870 700 {lab=VDDA,VSSA}
C {custom_devs/lab_pin2.sym} 870 700 0 1 {name=g15 lab=VDDA,VSSA pinnumber=1}
N 850 820 870 820 {lab=GP2}
C {custom_devs/lab1_pin.sym} 870 820 0 1 {name=g16 lab=GP2 pinnumber=1}
N 850 790 870 790 {lab=GP1}
C {custom_devs/lab1_pin.sym} 870 790 0 1 {name=g17 lab=GP1 pinnumber=1}
N 850 760 870 760 {lab=GN2}
C {custom_devs/lab1_pin.sym} 870 760 0 1 {name=g18 lab=GN2 pinnumber=1}
N 850 730 870 730 {lab=GN1}
C {custom_devs/lab1_pin.sym} 870 730 0 1 {name=g19 lab=GN1 pinnumber=1}
N 830 850 850 850 {lab=SP1}
C {custom_devs/lab1_pin.sym} 830 850 0 0 {name=g20 lab=SP1 pinnumber=1}
N 830 910 850 910 {lab=SN1}
C {custom_devs/lab1_pin.sym} 830 910 0 0 {name=g21 lab=SN1 pinnumber=1}
C {custom_devs/title.sym} 900 620 0 0 {name=l1 author="Kenneth Martin"}
C {spice/sym/NMOS.sym} 1070 930 0 0 {name=MN2 spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {spice/sym/PMOS.sym} 1070 810 0 0 {name=MP2 spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/PMOS.sym} 1070 720 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/NMOS.sym} 1070 1020 0 0 {name=MN1 spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {custom_devs/ipin.sym} 850 700 0 0 {name=g22 lab=VDDA,VSSA pinnumber=0}
C {custom_devs/ipin.sym} 850 820 0 0 {name=g23 lab=GP2 pinnumber=0}
C {custom_devs/ipin.sym} 850 790 0 0 {name=g24 lab=GP1 pinnumber=0}
C {custom_devs/ipin.sym} 850 760 0 0 {name=g25 lab=GN2 pinnumber=0}
C {custom_devs/ipin.sym} 850 730 0 0 {name=g26 lab=GN1 pinnumber=0}
C {custom_devs/iopin.sym} 850 850 0 0 {name=g27 lab=SP1 pinnumber=1}
C {custom_devs/iopin.sym} 850 910 0 0 {name=g28 lab=SN1 pinnumber=1}
C {custom_devs/iopin.sym} 850 880 0 0 {name=g29 lab=O pinnumber=1}
