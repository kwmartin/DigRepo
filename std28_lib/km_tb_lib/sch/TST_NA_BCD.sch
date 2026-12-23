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
N 210 230 240 230 {lab=BN}
N 200 310 220 310 {lab=OUT}
N 210 210 240 210 {lab=AN}
N 210 190 240 190 {lab=VDD,VSS}
N 210 250 240 250 {lab=CN}
N 400 350 410 350 {lab=VDD,VSS}
N 470 330 620 330 {lab=A}
N 370 330 410 330 {lab=AN}
N 400 430 410 430 {lab=VDD,VSS}
N 370 410 410 410 {lab=BN}
N 400 510 410 510 {lab=VDD,VSS}
N 370 490 410 490 {lab=CN}
N 470 490 550 490 {lab=C}
N 550 370 550 490 {lab=C}
N 550 370 620 370 {lab=C}
N 470 410 530 410 {lab=B}
N 530 350 530 410 {lab=B}
N 530 350 620 350 {lab=B}
N 870 360 910 360 {lab=OUTN}
N 890 480 890 500 {lab=VSS}
N 890 360 890 380 {lab=OUTN}
N 720 330 770 330 {lab=OUT}
N 770 330 770 360 {lab=OUT}
N 770 360 810 360 {lab=OUT}
N 800 380 810 380 {lab=VDD,VSS}
N 400 590 410 590 {lab=VDD,VSS}
N 370 570 410 570 {lab=CN}
N 570 390 620 390 {lab=D}
N 570 390 570 570 {lab=D}
N 470 570 570 570 {lab=D}
N 210 270 240 270 {lab=DN}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g1 lab=BN pinnumber=1}
C {custom_devs/lab_pin2.sym} 240 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g120 lab=BN pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 220 310 0 0 {name=g120 lab=OUT pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 310 0 0 {name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g22 lab=AN pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g23 lab=AN pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g3 lab=CN pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g4 lab=CN pinnumber=0}
C {custom_devs/lab_pin2.sym} 620 410 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 330 0 0 {name=g18 lab=AN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 410 300 0 0 {name=INV_IDL5  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 400 350 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 410 0 0 {name=g20 lab=BN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 410 380 0 0 {name=INV_IDL6  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 400 430 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 370 490 0 0 {name=g24 lab=CN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 410 460 0 0 {name=INV_IDL7  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 400 510 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 330 0 0 {name=g33 lab=A pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 350 0 0 {name=g34 lab=B pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 370 0 0 {name=g35 lab=C pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 810 330 0 0 {name=INV_IDL2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 800 380 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 360 0 1 {name=g27 lab=OUTN pinnumber=1}
C {spice/sym/CAP.sym} 910 380 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 890 500 0 1 {name=g28 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 770 330 0 1 {name=l2 lab=OUT pinnumber=1}
C {km_lib/sym/KM_NA_BCD.sym} 620 300 0 0 {name=X2 spiceprefix=X circuit=async}
C {custom_devs/lab1_pin.sym} 370 570 0 0 {name=g5 lab=DN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 410 540 0 0 {name=INV_IDL1  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 400 590 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 270 0 1 {name=g7 lab=DN pinnumber=1}
C {custom_devs/ipin.sym} 210 270 0 0 {name=g8 lab=DN pinnumber=0}
C {custom_devs/lab1_wire.sym} 600 390 0 0 {name=g9 lab=D pinnumber=1}
