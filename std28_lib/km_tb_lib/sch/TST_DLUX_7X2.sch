v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 210 350 240 350 {lab=CLK}
N 200 390 220 390 {lab=QP1}
N 200 410 220 410 {lab=QN1}
N 900 400 920 400 {lab=VDD,VSS}
N 770 380 920 380 {lab=QP1}
N 980 380 1020 380 {lab=QN2}
N 1000 500 1000 520 {lab=VSS}
N 1000 380 1000 400 {lab=QN2}
N 210 230 240 230 {lab=U}
N 770 400 790 400 {lab=QN1}
N 670 500 690 500 {lab=VDD,VSS}
N 670 480 690 480 {lab=CLK}
N 670 440 690 440 {lab=INIT}
N 670 460 690 460 {lab=Q0}
N 670 360 690 360 {lab=U}
N 670 380 690 380 {lab=L}
N 670 400 690 400 {lab=LI}
N 670 420 690 420 {lab=QN1}
N 210 250 240 250 {lab=L}
N 210 270 240 270 {lab=LI}
N 210 310 240 310 {lab=INIT}
N 210 330 240 330 {lab=Q0}
N 210 190 240 190 {lab=VDD,VSS}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 350 0 1 {name=g1 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 240 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 350 0 0 {name=g120 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 220 390 0 0 {name=g120 lab=QP1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 390 0 0 {name=g2 lab=QP1 pinnumber=1}
C {custom_devs/opin.sym} 220 410 0 0 {name=g120 lab=QN1 pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 410 0 0 {name=g2 lab=QN1 pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 920 350 0 0 {name=INV_IDL  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 900 400 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1020 380 0 1 {name=g5 lab=QN2 pinnumber=1}
C {spice/sym/CAP.sym} 1020 400 1 0 {name=CLD spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 1000 520 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g6 lab=U pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g8 lab=U pinnumber=0}
C {custom_devs/lab_wire2.sym} 810 380 0 1 {name=l13 lab=QP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 400 0 1 {name=g14 lab=QN1 pinnumber=1}
C {cstmdig28/sym/DLUX_7X2.sym} 690 330 0 0 {name=X1}
C {custom_devs/lab_pin2.sym} 670 500 0 0 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 480 0 0 {name=g4 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 440 0 0 {name=g13 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 460 0 0 {name=g15 lab=Q0 pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 360 0 0 {name=g16 lab=U pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 380 0 0 {name=g17 lab=L pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 400 0 0 {name=g18 lab=LI pinnumber=1}
C {custom_devs/lab1_pin.sym} 670 420 0 0 {name=g19 lab=QN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g9 lab=L pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g10 lab=L pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 270 0 1 {name=g11 lab=LI pinnumber=1}
C {custom_devs/ipin.sym} 210 270 0 0 {name=g12 lab=LI pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 310 0 1 {name=g22 lab=INIT pinnumber=1}
C {custom_devs/ipin.sym} 210 310 0 0 {name=g23 lab=INIT pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 330 0 1 {name=g24 lab=Q0 pinnumber=1}
C {custom_devs/ipin.sym} 210 330 0 0 {name=g25 lab=Q0 pinnumber=0}
