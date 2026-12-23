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
N 210 690 230 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 230 690 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 210 720 230 720 {lab=IN[9:0]}
C {custom_devs/lab1_pin.sym} 230 720 0 1 {name=g2 lab=IN[9:0] pinnumber=1}
N 210 750 230 750 {lab=K[7:0]}
C {custom_devs/lab1_pin.sym} 230 750 0 1 {name=g3 lab=K[7:0] pinnumber=1}
N 190 780 210 780 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 190 780 0 0 {name=g4 lab=OUT[9:0] pinnumber=1}
N 830 730 850 730 {lab=K[7:4]}
C {custom_devs/lab1_pin.sym} 830 730 0 0 {name=g5 lab=K[7:4] pinnumber=1}
N 830 750 850 750 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 830 750 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
N 600 710 850 710 {lab=G[9:0]}
C {custom_devs/lab1_wire.sym} 710 710 0 0 {name=g7 lab=G[9:0] pinnumber=1}
N 440 730 460 730 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 440 730 0 0 {name=g8 lab=VDD,VSS pinnumber=1}
N 440 710 460 710 {lab=IN[9:0]}
C {custom_devs/lab1_pin.sym} 440 710 0 0 {name=g9 lab=IN[9:0] pinnumber=1}
N 990 730 1010 730 {lab=S1_[9:0]}
C {custom_devs/lab1_pin.sym} 1010 730 0 1 {name=g10 lab=S1_[9:0] pinnumber=1}
N 990 930 1010 930 {lab=S2_[5:0]}
C {custom_devs/lab1_pin.sym} 1010 930 0 1 {name=g11 lab=S2_[5:0] pinnumber=1}
N 830 930 850 930 {lab=K[3:0]}
C {custom_devs/lab1_pin.sym} 830 930 0 0 {name=g12 lab=K[3:0] pinnumber=1}
N 830 950 850 950 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 830 950 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
N 830 910 850 910 {lab=G[9:4]}
C {custom_devs/lab1_pin.sym} 830 910 0 0 {name=g14 lab=G[9:4] pinnumber=1}
N 1300 880 1310 880 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 1300 880 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
N 1430 820 1450 820 {lab=P}
C {custom_devs/lab1_pin.sym} 1450 820 0 1 {name=g16 lab=P pinnumber=1}
N 1430 800 1450 800 {lab=G}
C {custom_devs/lab1_pin.sym} 1450 800 0 1 {name=g17 lab=G pinnumber=1}
N 1430 860 1450 860 {lab=CO}
C {custom_devs/lab1_pin.sym} 1450 860 0 1 {name=g18 lab=CO pinnumber=1}
N 1290 840 1310 840 {lab=VSS,VSS,VSS,VSS,S2_[5:0]}
C {custom_devs/lab_pin2.sym} 1290 840 0 0 {name=g19 lab=VSS,VSS,VSS,VSS,S2_[5:0] pinnumber=1}
N 1290 820 1310 820 {lab=S1_[9:0]}
C {custom_devs/lab1_pin.sym} 1290 820 0 0 {name=g20 lab=S1_[9:0] pinnumber=1}
N 1430 840 1450 840 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 1450 840 0 1 {name=g21 lab=OUT[9:0] pinnumber=1}
N 1290 800 1310 800 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1290 800 0 0 {name=g22 lab=VSS pinnumber=1}
C {custom_devs/title.sym} 260 610 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 210 690 0 0 {name=g23 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 210 720 0 0 {name=g24 lab=IN[9:0] pinnumber=0}
C {custom_devs/ipin.sym} 210 750 0 0 {name=g25 lab=K[7:0] pinnumber=0}
C {custom_devs/opin.sym} 210 780 0 0 {name=g26 lab=OUT[9:0] pinnumber=1}
C {km_lib/sym/M2M_MULTX4BTS2.sym} 850 680 0 0 {name=KMLT1 spiceprefix=X}
C {km_lib/sym/M2M_MULTX25P1.sym} 460 680 0 0 {name=GMLT spiceprefix=X}
C {km_lib/sym/M4M_MULTX4BTS.sym} 850 880 0 0 {name=KMLT2 spiceprefix=X}
C {km_lib/sym/CLA10.sym} 1310 770 0 0 {name=ADDR1R spiceprefix=X}
