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
N 140 180 170 180 {lab=VDD,VSS}
N 140 210 170 210 {lab=D}
N 2000 90 2030 90 {lab=QP}
N 140 240 170 240 {lab=R}
N 140 270 170 270 {lab=CLK}
N 440 250 460 250 {lab=CN}
N 440 230 460 230 {lab=CP}
N 450 270 460 270 {lab=VDD,VSS}
N 620 270 630 270 {lab=VDD,VSS}
N 610 230 630 230 {lab=CN}
N 610 250 630 250 {lab=CP}
N 440 210 460 210 {lab=R}
N 610 210 630 210 {lab=R}
N 540 190 630 190 {lab=L0}
N 440 190 460 190 {lab=D}
N 850 190 870 190 {lab=QP}
N 410 350 430 350 {lab=D}
N 410 370 430 370 {lab=QP}
N 420 390 430 390 {lab=VDD,VSS}
N 510 360 530 360 {lab=E}
N 630 350 650 350 {lab=E}
N 630 370 650 370 {lab=CLK}
N 640 390 650 390 {lab=VDD,VSS}
N 710 360 730 360 {lab=CP}
N 710 380 730 380 {lab=CN}
N 780 210 790 210 {lab=VDD,VSS}
N 710 190 790 190 {lab=Q_P}
C {custom_devs/lab_pin2.sym} 170 180 0 1 {\{name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 210 0 1 {\{name=g2 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 2000 90 0 0 {\{name=g3 lab=QP pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 240 0 1 {\{name=g4 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 270 0 1 {\{name=g10 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 250 0 0 {\{name=g11 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 230 0 0 {\{name=g12 lab=CP pinnumber=1}
C {custom_devs/lab_pin2.sym} 450 270 0 0 {\{name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 620 270 0 0 {\{name=g14 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 230 0 0 {\{name=g15 lab=CN pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 250 0 0 {\{name=g16 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 210 0 0 {\{name=g17 lab=R pinnumber=1}
C {custom_devs/lab1_pin.sym} 610 210 0 0 {\{name=g18 lab=R pinnumber=1}
C {custom_devs/lab1_wire.sym} 585 190 0 0 {\{name=g19 lab=L0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 190 0 0 {\{name=g20 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 190 0 1 {\{name=g21 lab=QP pinnumber=1}
C {custom_devs/title.sym} 210 70 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 140 210 0 0 {\{name=g22 lab=D pinnumber=0}
C {custom_devs/ipin.sym} 140 180 0 0 {\{name=g23 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 2030 90 0 0 {\{name=g24 lab=QP pinnumber=1}
C {custom_devs/ipin.sym} 140 240 0 0 {\{name=g25 lab=R pinnumber=0}
C {custom_devs/ipin.sym} 140 270 0 0 {\{name=g26 lab=CLK pinnumber=0}
C {custom_devs/lab1_pin.sym} 410 350 0 0 {\{name=g5 lab=D pinnumber=1}
C {custom_devs/lab1_pin.sym} 410 370 0 0 {\{name=g6 lab=QP pinnumber=1}
C {custom_devs/lab_pin2.sym} 420 390 0 0 {\{name=g7 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 530 360 0 1 {\{name=g8 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 630 350 0 0 {\{name=g9 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 630 370 0 0 {\{name=g10 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 640 390 0 0 {\{name=g11 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 360 0 1 {\{name=g12 lab=CP pinnumber=1}
C {custom_devs/lab1_pin.sym} 730 380 0 1 {\{name=g13 lab=CN pinnumber=1}
C {diglib28/sym/EXOR1_2X1.sym} 430 330 0 0 {name=EXOR}
C {diglib28/sym/SE2DIFFb_1X2.sym} 650 340 0 0 {name=S2}
C {diglib28/sym/LTCHR_4X1.sym} 460 160 0 0 {name=L_0}
C {diglib28/sym/LTCHR_4X1.sym} 630 160 0 0 {name=L_1}
C {custom_devs/lab_pin2.sym} 780 210 0 0 {name=g30 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/BUF6_1X1.sym} 790 160 0 0 {name=BUF}
C {custom_devs/lab1_wire.sym} 730 190 0 1 {\{name=g21 lab=Q_P pinnumber=1}
