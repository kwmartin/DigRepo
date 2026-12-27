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
N 240 190 270 190 {lab=C}
N 240 100 270 100 {lab=VDD,VSS}
N 240 160 270 160 {lab=B}
N 240 130 270 130 {lab=A}
N 1995 125 2015 125 {lab=OUT}
N 240 220 270 220 {lab=D}
N 660 480 680 480 {lab=SN3}
N 660 520 680 520 {lab=SN2}
N 660 440 680 440 {lab=SN4}
N 660 300 760 300 {lab=OUTM}
N 660 390 760 390 {lab=OUTM}
N 760 300 760 390 {lab=OUTM}
N 600 190 600 210 {lab=OUTM}
N 600 190 760 190 {lab=OUTM}
N 760 190 760 300 {lab=OUTM}
N 660 260 680 260 {lab=VDD}
N 660 340 680 340 {lab=VDD}
N 500 500 520 500 {lab=C}
N 500 460 520 460 {lab=B}
N 500 420 520 420 {lab=A}
N 500 360 520 360 {lab=A}
N 500 320 520 320 {lab=B}
N 500 280 520 280 {lab=C}
N 500 240 520 240 {lab=D}
N 500 540 520 540 {lab=D}
N 510 560 520 560 {lab=VDD,VSS}
N 600 570 600 590 {lab=VSS}
N 790 410 800 410 {lab=VDD,VSS}
N 760 390 800 390 {lab=OUTM}
N 860 390 880 390 {lab=OUT}
N 760 300 780 300 {lab=OUTM}
C {custom_devs/lab1_pin.sym} 270 190 0 1 {\{name=g31 lab=C pinnumber=1}
C {custom_devs/lab_pin2.sym} 270 100 0 1 {\{name=g32 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 160 0 1 {\{name=g33 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 130 0 1 {\{name=g34 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 1995 125 0 0 {\{name=g35 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 270 220 0 1 {\{name=g36 lab=D pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 240 190 0 0 {\{name=g37 lab=C pinnumber=0}
C {custom_devs/ipin.sym} 240 100 0 0 {\{name=g38 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 240 130 0 0 {\{name=g39 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 240 160 0 0 {\{name=g40 lab=B pinnumber=0}
C {custom_devs/opin.sym} 2015 125 0 0 {\{name=g41 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 240 220 0 0 {\{name=g42 lab=D pinnumber=0}
C {km_lib/sym/KM_TRN_ARRY4B_12.sym} 520 210 0 0 {name=ARRY}
C {custom_devs/lab1_pin.sym} 680 480 0 1 {\{name=g22 lab=SN3 pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 520 0 1 {\{name=g24 lab=SN2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 440 0 1 {\{name=g22 lab=SN4 pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 390 0 1 {\{name=g7 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 260 0 1 {\{name=g23 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 680 340 0 1 {\{name=g23 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 500 0 0 {\{name=g8 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 460 0 0 {\{name=g15 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 420 0 0 {\{name=g17 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 360 0 0 {\{name=g16 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 320 0 0 {\{name=g20 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 280 0 0 {\{name=g21 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 240 0 0 {\{name=g21 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 540 0 0 {\{name=g21 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 510 560 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 600 590 0 1 {\{name=g6 lab=VSS pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 800 360 0 0 {name=X1}
C {custom_devs/lab_pin2.sym} 790 410 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 780 300 0 1 {\{name=g7 lab=OUTM pinnumber=1}
