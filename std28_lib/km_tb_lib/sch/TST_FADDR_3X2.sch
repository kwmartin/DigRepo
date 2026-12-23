v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 210 250 240 250 {lab=BN}
N 200 290 220 290 {lab=SUM}
N 200 310 220 310 {lab=COUT}
N 210 230 240 230 {lab=AN}
N 210 190 240 190 {lab=VDD,VSS}
N 210 210 240 210 {lab=CINN}
N 430 350 440 350 {lab=VDD,VSS}
N 500 330 620 330 {lab=CIN}
N 400 330 440 330 {lab=CINN}
N 430 430 440 430 {lab=VDD,VSS}
N 400 410 440 410 {lab=AN}
N 430 510 440 510 {lab=VDD,VSS}
N 400 490 440 490 {lab=BN}
N 500 490 580 490 {lab=B}
N 580 370 580 490 {lab=B}
N 580 370 620 370 {lab=B}
N 500 410 560 410 {lab=A}
N 560 350 560 410 {lab=A}
N 560 350 620 350 {lab=A}
N 1080 330 1120 330 {lab=SN}
N 1100 450 1100 470 {lab=VSS}
N 1100 330 1100 350 {lab=SN}
N 910 380 950 380 {lab=CON}
N 930 500 930 520 {lab=VSS}
N 930 380 930 400 {lab=CON}
N 760 330 1020 330 {lab=SUM}
N 760 350 810 350 {lab=COUT}
N 810 350 810 380 {lab=COUT}
N 810 380 850 380 {lab=COUT}
N 840 400 850 400 {lab=VDD,VSS}
N 1010 350 1020 350 {lab=VDD,VSS}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g1 lab=BN pinnumber=1}
C {custom_devs/lab_pin2.sym} 240 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g120 lab=BN pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 220 290 0 0 {name=g120 lab=SUM pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 290 0 0 {name=g2 lab=SUM pinnumber=1}
C {custom_devs/opin.sym} 220 310 0 0 {name=g120 lab=COUT pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 310 0 0 {name=g2 lab=COUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g22 lab=AN pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g23 lab=AN pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g3 lab=CINN pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g4 lab=CINN pinnumber=0}
C {diglib28/sym/FADDR_3X2.sym} 620 300 0 0 {name=FADDR}
C {custom_devs/lab_pin2.sym} 620 390 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 330 0 0 {name=g18 lab=CINN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 440 300 0 0 {name=INV_IDL5  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 430 350 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 410 0 0 {name=g20 lab=AN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 440 380 0 0 {name=INV_IDL6  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 430 430 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 490 0 0 {name=g24 lab=BN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 440 460 0 0 {name=INV_IDL7  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 430 510 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 330 0 0 {name=g33 lab=CIN pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 350 0 0 {name=g34 lab=A pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 370 0 0 {name=g35 lab=B pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 1020 300 0 0 {name=INV_IDL3  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 1010 350 0 0 {name=g5 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1120 330 0 1 {name=g6 lab=SN pinnumber=1}
C {spice/sym/CAP.sym} 1120 350 1 0 {name=CLD1 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 1100 470 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 810 330 0 1 {name=l13 lab=SUM pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 850 350 0 0 {name=INV_IDL2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 840 400 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 950 380 0 1 {name=g27 lab=CON pinnumber=1}
C {spice/sym/CAP.sym} 950 400 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 930 520 0 1 {name=g28 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 810 350 0 1 {name=l2 lab=COUT pinnumber=1}
N 760 330 720 330 {lab=SUM}
N 760 350 720 350 {lab=COUT}
