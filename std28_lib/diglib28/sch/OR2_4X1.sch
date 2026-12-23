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
N 150 190 180 190 {lab=A}
N 150 220 180 220 {lab=B}
N 150 250 180 250 {lab=C}
N 150 280 180 280 {lab=D}
N 150 80 190 80 {lab=VDD,VSS}
N 2025 135 2065 135 {lab=OUT}
N 860 640 880 640 {lab=VSS}
N 860 560 880 560 {lab=VSS}
N 860 510 960 510 {lab=OUTB}
N 800 310 800 330 {lab=VDD}
N 860 380 880 380 {lab=SP2}
N 860 460 880 460 {lab=SP4}
N 700 620 720 620 {lab=C}
N 700 580 720 580 {lab=B}
N 700 540 720 540 {lab=A}
N 700 480 720 480 {lab=A}
N 700 440 720 440 {lab=B}
N 700 400 720 400 {lab=C}
N 700 360 720 360 {lab=D}
N 700 660 720 660 {lab=D}
N 710 680 720 680 {lab=VDD,VSS}
N 800 690 800 710 {lab=OUTB}
N 990 530 1000 530 {lab=VDD,VSS}
N 1060 510 1080 510 {lab=OUT}
N 960 510 1000 510 {lab=OUTB}
N 940 600 960 600 {lab=OUTB}
N 860 600 940 600 {lab=OUTB}
N 940 510 940 600 {lab=OUTB}
N 800 710 940 710 {lab=OUTB}
N 940 600 940 710 {lab=OUTB}
N 860 420 880 420 {lab=SP3}
C {custom_devs/lab1_pin.sym} 180 190 0 1 {\{name=g1 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 220 0 1 {\{name=g2 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 250 0 1 {\{name=g3 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 280 0 1 {\{name=g4 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 190 80 0 1 {\{name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 2025 135 0 0 {\{name=g31 lab=OUT pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 150 190 0 0 {\{name=g32 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 150 220 0 0 {\{name=g33 lab=B pinnumber=0}
C {custom_devs/ipin.sym} 150 250 0 0 {\{name=g34 lab=C pinnumber=0}
C {custom_devs/ipin.sym} 150 280 0 0 {\{name=g35 lab=D pinnumber=0}
C {custom_devs/ipin.sym} 150 80 0 0 {\{name=g36 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 2065 135 0 0 {\{name=g37 lab=OUT pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY4B_12.sym} 720 330 0 0 {name=ARRY}
C {custom_devs/lab1_pin.sym} 880 640 0 1 {\{name=g24 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 560 0 1 {\{name=g22 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 510 0 1 {\{name=g7 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 620 0 0 {\{name=g8 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 580 0 0 {\{name=g15 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 540 0 0 {\{name=g17 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 480 0 0 {\{name=g16 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 440 0 0 {\{name=g20 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 400 0 0 {\{name=g21 lab=C pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 360 0 0 {\{name=g21 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 660 0 0 {\{name=g21 lab=D pinnumber=1}
C {custom_devs/lab_pin2.sym} 710 680 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV4_1X1.sym} 1000 480 0 0 {name=X1}
C {custom_devs/lab_pin2.sym} 990 530 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 960 600 0 1 {\{name=g7 lab=OUTB pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 420 0 1 {\{name=g24 lab=SP3 pinnumber=1}
C {custom_devs/lab1_pin.sym} 800 310 0 1 {\{name=g22 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 380 0 1 {\{name=g24 lab=SP2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 880 460 0 1 {\{name=g24 lab=SP4 pinnumber=1}
