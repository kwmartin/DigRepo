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
N 850 650 870 650 {lab=GN1}
C {custom_devs/lab1_pin.sym} 870 650 0 1 {name=g1 lab=GN1 pinnumber=1}
N 850 680 870 680 {lab=GN2}
C {custom_devs/lab1_pin.sym} 870 680 0 1 {name=g2 lab=GN2 pinnumber=1}
N 850 710 870 710 {lab=GP1}
C {custom_devs/lab1_pin.sym} 870 710 0 1 {name=g3 lab=GP1 pinnumber=1}
N 1120 660 1130 660 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1130 660 0 1 {name=g4 lab=VDDA pinnumber=1}
N 1110 940 1110 920 {lab=SN2}
N 1110 920 1110 900 {lab=SN2}
N 1110 920 1130 920 {lab=SN2}
C {custom_devs/lab1_pin.sym} 1130 920 0 1 {name=g5 lab=SN2 pinnumber=1}
N 1120 980 1130 980 {lab=VSSA}
C {custom_devs/lab_pin2.sym} 1130 980 0 1 {name=g6 lab=VSSA pinnumber=1}
N 1120 880 1130 880 {lab=VSSA}
C {custom_devs/lab_pin2.sym} 1130 880 0 1 {name=g7 lab=VSSA pinnumber=1}
N 1120 760 1130 760 {lab=VDDA}
C {custom_devs/lab_pin2.sym} 1130 760 0 1 {name=g8 lab=VDDA pinnumber=1}
N 1110 1020 1110 1000 {lab=SN1}
C {custom_devs/lab1_pin.sym} 1110 1020 0 1 {name=g9 lab=SN1 pinnumber=1}
N 1110 740 1110 720 {lab=SP2}
N 1110 720 1110 700 {lab=SP2}
N 1110 720 1130 720 {lab=SP2}
C {custom_devs/lab1_pin.sym} 1130 720 0 1 {name=g10 lab=SP2 pinnumber=1}
N 1110 640 1110 620 {lab=SP1}
C {custom_devs/lab1_pin.sym} 1110 620 0 1 {name=g11 lab=SP1 pinnumber=1}
N 1050 670 1070 670 {lab=GP1}
C {custom_devs/lab1_pin.sym} 1050 670 0 0 {name=g12 lab=GP1 pinnumber=1}
N 1050 970 1070 970 {lab=GN1}
C {custom_devs/lab1_pin.sym} 1050 970 0 0 {name=g13 lab=GN1 pinnumber=1}
N 850 740 870 740 {lab=GP2}
C {custom_devs/lab1_pin.sym} 870 740 0 1 {name=g14 lab=GP2 pinnumber=1}
N 1050 870 1070 870 {lab=GN2}
C {custom_devs/lab1_pin.sym} 1050 870 0 0 {name=g15 lab=GN2 pinnumber=1}
N 1050 770 1070 770 {lab=GP2}
C {custom_devs/lab1_pin.sym} 1050 770 0 0 {name=g16 lab=GP2 pinnumber=1}
N 1110 820 1110 800 {lab=O}
N 1110 840 1110 820 {lab=O}
N 1110 820 1130 820 {lab=O}
C {custom_devs/lab1_pin.sym} 1130 820 0 1 {name=g17 lab=O pinnumber=1}
N 850 620 870 620 {lab=VDDA,VSSA}
C {custom_devs/lab_pin2.sym} 870 620 0 1 {name=g18 lab=VDDA,VSSA pinnumber=1}
N 830 830 850 830 {lab=O}
C {custom_devs/lab1_pin.sym} 830 830 0 0 {name=g19 lab=O pinnumber=1}
N 830 800 850 800 {lab=SP2}
C {custom_devs/lab1_pin.sym} 830 800 0 0 {name=g20 lab=SP2 pinnumber=1}
N 830 770 850 770 {lab=SP1}
C {custom_devs/lab1_pin.sym} 830 770 0 0 {name=g21 lab=SP1 pinnumber=1}
N 830 860 850 860 {lab=SN2}
C {custom_devs/lab1_pin.sym} 830 860 0 0 {name=g22 lab=SN2 pinnumber=1}
N 830 890 850 890 {lab=SN1}
C {custom_devs/lab1_pin.sym} 830 890 0 0 {name=g23 lab=SN1 pinnumber=1}
C {custom_devs/title.sym} 900 540 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 850 650 0 0 {name=g24 lab=GN1 pinnumber=0}
C {custom_devs/ipin.sym} 850 680 0 0 {name=g25 lab=GN2 pinnumber=0}
C {custom_devs/ipin.sym} 850 710 0 0 {name=g26 lab=GP1 pinnumber=0}
C {spice/sym/NMOS.sym} 1070 840 0 0 {name=MN2 spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {spice/sym/PMOS.sym} 1070 740 0 0 {name=MP2 spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/PMOS.sym} 1070 640 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/NMOS.sym} 1070 940 0 0 {name=MN1 spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {custom_devs/ipin.sym} 850 740 0 0 {name=g27 lab=GP2 pinnumber=0}
C {custom_devs/ipin.sym} 850 620 0 0 {name=g28 lab=VDDA,VSSA pinnumber=0}
C {custom_devs/iopin.sym} 850 830 0 0 {name=g29 lab=O pinnumber=1}
C {custom_devs/iopin.sym} 850 800 0 0 {name=g30 lab=SP2 pinnumber=1}
C {custom_devs/iopin.sym} 850 770 0 0 {name=g31 lab=SP1 pinnumber=1}
C {custom_devs/iopin.sym} 850 860 0 0 {name=g32 lab=SN2 pinnumber=1}
C {custom_devs/iopin.sym} 850 890 0 0 {name=g33 lab=SN1 pinnumber=1}
