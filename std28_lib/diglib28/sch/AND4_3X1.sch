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
N 230 210 260 210 {lab=C}
N 230 120 260 120 {lab=VDD,VSS}
N 230 180 260 180 {lab=B}
N 230 150 260 150 {lab=A}
N 1985 145 2005 145 {lab=OUT}
N 640 580 640 600 {lab=VSS}
N 540 550 560 550 {lab=C}
N 540 510 560 510 {lab=B}
N 540 410 560 410 {lab=A}
N 540 470 560 470 {lab=A}
N 550 570 560 570 {lab=VDD,VSS}
N 640 280 640 300 {lab=VDD}
N 540 370 560 370 {lab=B}
N 540 330 560 330 {lab=C}
N 700 490 720 490 {lab=SN3}
N 700 390 720 390 {lab=VDD}
N 700 530 720 530 {lab=SN2}
N 790 460 800 460 {lab=VDD,VSS}
N 860 440 880 440 {lab=OUT}
N 700 350 760 350 {lab=OUTM}
N 760 350 760 440 {lab=OUTM}
N 700 440 760 440 {lab=OUTM}
N 760 440 800 440 {lab=OUTM}
N 760 350 780 350 {lab=OUTM}
C {custom_devs/lab1_pin.sym} 260 210 0 1 {\{name=g25 lab=C pinnumber=1}
C {custom_devs/lab_pin2.sym} 260 120 0 1 {\{name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 180 0 1 {\{name=g27 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 150 0 1 {\{name=g28 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 1985 145 0 0 {\{name=g29 lab=OUT pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 230 210 0 0 {\{name=g30 lab=C pinnumber=0}
C {devices/ipin.sym} 230 120 0 0 {\{name=g31 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 230 150 0 0 {\{name=g32 lab=A pinnumber=0}
C {devices/ipin.sym} 230 180 0 0 {\{name=g33 lab=B pinnumber=0}
C {devices/opin.sym} 2005 145 0 0 {\{name=g34 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 640 600 0 1 {\{name=g6 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 350 0 1 {\{name=g7 lab=OUTM pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 550 0 0 {\{name=g8 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 510 0 0 {\{name=g15 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 410 0 0 {\{name=g16 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 470 0 0 {\{name=g17 lab=A pinnumber=1}
C {custom_devs/lab_pin2.sym} 550 570 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 640 280 0 1 {\{name=g19 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 370 0 0 {\{name=g20 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 330 0 0 {\{name=g21 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 490 0 1 {\{name=g22 lab=SN3 pinnumber=1}
C {custom_devs/lab_pin2.sym} 720 390 0 1 {\{name=g23 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 720 530 0 1 {\{name=g24 lab=SN2 pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY3B_12.sym} 560 300 0 0 {name=TARY0}
C {custom_devs/lab1_pin.sym} 880 440 0 1 {\{name=g7 lab=OUT pinnumber=1}
C {diglib28/sym/INV4_1X1.sym} 800 410 0 0 {name=X1}
C {custom_devs/lab_pin2.sym} 790 460 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
