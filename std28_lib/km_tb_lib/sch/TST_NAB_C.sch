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
N 200 290 220 290 {lab=OUT}
N 210 210 240 210 {lab=AN}
N 210 190 240 190 {lab=VDD,VSS}
N 210 250 240 250 {lab=C}
N 430 350 440 350 {lab=VDD,VSS}
N 500 330 620 330 {lab=A}
N 400 330 440 330 {lab=AN}
N 430 430 440 430 {lab=VDD,VSS}
N 400 410 440 410 {lab=BN}
N 430 510 440 510 {lab=VDD,VSS}
N 400 490 440 490 {lab=CN}
N 500 490 580 490 {lab=B}
N 580 370 580 490 {lab=B}
N 580 370 620 370 {lab=B}
N 500 410 560 410 {lab=B}
N 560 350 560 410 {lab=B}
N 560 350 620 350 {lab=B}
N 870 380 910 380 {lab=OUTN}
N 890 500 890 520 {lab=VSS}
N 890 380 890 400 {lab=OUTN}
N 720 350 770 350 {lab=OUT}
N 770 350 770 380 {lab=OUT}
N 770 380 810 380 {lab=OUT}
N 800 400 810 400 {lab=VDD,VSS}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g1 lab=BN pinnumber=1}
C {custom_devs/lab_pin2.sym} 240 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g120 lab=BN pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 220 290 0 0 {name=g120 lab=OUT pinnumber=0}
C {custom_devs/lab1_pin.sym} 200 290 0 0 {name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g22 lab=AN pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g23 lab=AN pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 250 0 1 {name=g3 lab=C pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=g4 lab=CN pinnumber=0}
C {custom_devs/lab_pin2.sym} 620 390 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 330 0 0 {name=g18 lab=AN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 440 300 0 0 {name=INV_IDL5  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 430 350 0 0 {name=g19 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 410 0 0 {name=g20 lab=BN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 440 380 0 0 {name=INV_IDL6  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 430 430 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 490 0 0 {name=g24 lab=CN pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 440 460 0 0 {name=INV_IDL7  IR=36.4u IF=33.12u k=2}
C {custom_devs/lab_pin2.sym} 430 510 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 330 0 0 {name=g33 lab=A pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 350 0 0 {name=g34 lab=B pinnumber=1}
C {custom_devs/lab1_wire.sym} 600 370 0 0 {name=g35 lab=C pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 810 350 0 0 {name=INV_IDL2  IR=75u IF=75u k=4}
C {custom_devs/lab_pin2.sym} 800 400 0 0 {name=g26 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 910 380 0 1 {name=g27 lab=OUTN pinnumber=1}
C {spice/sym/CAP.sym} 910 400 1 0 {name=CLD2 spiceprefix=C VALUE=5F m=1}
C {custom_devs/lab_pin2.sym} 890 520 0 1 {name=g28 lab=VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 770 350 0 1 {name=l2 lab=OUT pinnumber=1}
C {km_lib/sym/KM_NAB_C.sym} 620 300 0 0 {name=X1 spiceprefix=X circuit=async}
