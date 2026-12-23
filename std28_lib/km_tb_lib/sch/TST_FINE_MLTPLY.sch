v {xschem version=2.9.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
S {}
V {}
E {}
N 940 810 960 810 {lab=IN[9:0]}
C {custom_devs/lab1_pin.sym} 940 810 0 0 {{name=g1 lab=IN[9:0] pinnumber=1}}
N 940 830 960 830 {lab=K[7:0]}
C {custom_devs/lab1_pin.sym} 940 830 0 0 {{name=g2 lab=K[7:0] pinnumber=1}}
N 940 850 960 850 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 940 850 0 0 {{name=g3 lab=VDD,VSS pinnumber=1}}
N 1180 830 1200 830 {lab=OUT[9:0]}
C {custom_devs/lab1_pin.sym} 1200 830 0 1 {{name=g4 lab=OUT[9:0] pinnumber=1}}
C {custom_devs/title.sym} 700 100 0 0 {{name=l1 author="Kenneth Martin"}
C {km_lib/sym/M2M_FINE_MLTPLY.sym} 960 780 0 0 {name=FINE_MLTPLY}
N 1180 830 1100 830 {lab=OUT[9:0]}
