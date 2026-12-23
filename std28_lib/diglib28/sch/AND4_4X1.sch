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
N 220 220 250 220 {lab=D}
N 220 190 250 190 {lab=C}
N 220 100 250 100 {lab=VDD,VSS}
N 220 160 250 160 {lab=B}
N 220 130 250 130 {lab=A}
N 1975 125 1995 125 {lab=OUT}
N 620 600 640 600 {lab=SN3}
N 620 640 640 640 {lab=SN2}
N 620 560 640 560 {lab=SN4}
N 620 420 720 420 {lab=OUTM}
N 620 510 720 510 {lab=OUTM}
N 720 420 720 510 {lab=OUTM}
N 560 310 560 330 {lab=OUTM}
N 560 310 720 310 {lab=OUTM}
N 720 310 720 420 {lab=OUTM}
N 620 380 640 380 {lab=VDD}
N 620 460 640 460 {lab=VDD}
N 460 620 480 620 {lab=C}
N 460 580 480 580 {lab=B}
N 460 540 480 540 {lab=A}
N 460 480 480 480 {lab=A}
N 460 440 480 440 {lab=B}
N 460 400 480 400 {lab=C}
N 460 360 480 360 {lab=D}
N 460 660 480 660 {lab=D}
N 470 680 480 680 {lab=VDD,VSS}
N 560 690 560 710 {lab=VSS}
N 750 530 760 530 {lab=VDD,VSS}
N 720 510 760 510 {lab=OUTM}
N 820 510 840 510 {lab=OUT}
N 720 420 740 420 {lab=OUTM}
C {custom_devs/lab1_pin.sym} 250 220 0 1 {\{name=g31 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 190 0 1 {\{name=g32 lab=C pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 100 0 1 {\{name=g33 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 160 0 1 {\{name=g34 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 130 0 1 {\{name=g35 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 1975 125 0 0 {\{name=g36 lab=OUT pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 220 220 0 0 {\{name=g37 lab=D pinnumber=0}
C {devices/ipin.sym} 220 190 0 0 {\{name=g38 lab=C pinnumber=0}
C {devices/ipin.sym} 220 100 0 0 {\{name=g39 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 220 130 0 0 {\{name=g40 lab=A pinnumber=0}
C {devices/ipin.sym} 220 160 0 0 {\{name=g41 lab=B pinnumber=0}
C {devices/opin.sym} 1995 125 0 0 {\{name=g42 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY4B_12.sym} 480 330 0 0 {name=ARRY}
C {custom_devs/lab1_pin.sym} 640 600 0 1 {\{name=g22 lab=SN3 pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 640 0 1 {\{name=g24 lab=SN2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 640 560 0 1 {\{name=g22 lab=SN4 pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 510 0 1 {\{name=g7 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 640 380 0 1 {\{name=g23 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 640 460 0 1 {\{name=g23 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 620 0 0 {\{name=g8 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 580 0 0 {\{name=g15 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 540 0 0 {\{name=g17 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 480 0 0 {\{name=g16 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 440 0 0 {\{name=g20 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 400 0 0 {\{name=g21 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 360 0 0 {\{name=g21 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 660 0 0 {\{name=g21 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 680 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 560 710 0 1 {\{name=g6 lab=VSS pinnumber=1}
C {diglib28/sym/INV4_1X1.sym} 760 480 0 0 {name=X1}
C {custom_devs/lab_pin2.sym} 750 530 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 740 420 0 1 {\{name=g7 lab=OUTM pinnumber=1}
