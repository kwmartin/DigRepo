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
N 1230 730 1240 730 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1240 730 0 1 {name=g1 lab=VDDH pinnumber=1}
N 1230 890 1240 890 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1240 890 0 1 {name=g2 lab=VSS pinnumber=1}
N 1220 710 1220 690 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1220 690 0 1 {name=g3 lab=VDDH pinnumber=1}
N 1220 950 1220 910 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1220 950 0 1 {name=g4 lab=VSS pinnumber=1}
N 620 690 640 690 {lab=VDDH,VDD,VSS}
C {custom_devs/lab_pin2.sym} 640 690 0 1 {name=g5 lab=VDDH,VDD,VSS pinnumber=1}
N 620 720 640 720 {lab=IN}
C {custom_devs/lab1_pin.sym} 640 720 0 1 {name=g6 lab=IN pinnumber=1}
N 600 750 620 750 {lab=OUT}
C {custom_devs/lab1_pin.sym} 600 750 0 0 {name=g7 lab=OUT pinnumber=1}
N 1020 810 1120 810 {lab=INN}
N 1120 880 1180 880 {lab=INN}
N 1120 880 1120 810 {lab=INN}
N 1120 740 1180 740 {lab=INN}
N 1120 810 1120 740 {lab=INN}
C {custom_devs/lab1_pin.sym} 1120 845 0 1 {name=g8 lab=INN pinnumber=1}
N 1220 850 1220 810 {lab=OUT}
N 1220 810 1240 810 {lab=OUT}
N 1220 810 1220 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1240 810 0 1 {name=g9 lab=OUT pinnumber=1}
N 940 800 960 800 {lab=IN}
C {custom_devs/lab1_pin.sym} 940 800 0 0 {name=g10 lab=IN pinnumber=1}
N 950 820 960 820 {lab=VDDH,VDD,VSS}
C {custom_devs/lab_pin2.sym} 950 820 0 0 {name=g11 lab=VDDH,VDD,VSS pinnumber=1}
N 1020 790 1040 790 {lab=INP}
C {custom_devs/lab1_pin.sym} 1040 790 0 1 {name=g12 lab=INP pinnumber=1}
C {devices/title.sym} 640 610 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 620 720 0 0 {name=g13 lab=IN pinnumber=0}
C {devices/ipin.sym} 620 690 0 0 {name=g14 lab=VDDH,VDD,VSS pinnumber=0}
C {devices/opin.sym} 620 750 0 0 {name=g15 lab=OUT pinnumber=1}
C {spice/sym/PMOS_IO.sym} 1180 710 0 0 {name=MP2 spiceprefix=N LP2='F2*1.0' WP2='F2*16' AD='F2*J2*16' AS='F2*J2*16' PD='J2*2+F2*16' PS='J2*2+F2*16' NF=8}
C {spice/sym/NMOS_IO.sym} 1180 850 0 0 {name=MN2 spiceprefix=N LN2='F2*1.0' WN2='F2*8' AD='F2*J2*8' AS='F2*J2*8' PD='J2*2+F2*8' PS='J2*2+F2*8' NF=2}
C {km_lib/sym/KM_LVTO1P8.sym} 960 770 0 0 {name=LV_1 spiceprefix=X}
