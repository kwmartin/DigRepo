v {xschem version=3.4.8RC file_version=1.3
* xschem is copyright 2022 Stefan Frederik Shippers
}
G {}
K {}
V {}
S {}
F {}
E {}
N 210 190 230 190 {lab=SA[3:0]}
N 210 205 230 205 {lab=SB[3:0]}
N 210 220 230 220 {lab=SC[3:0]}
N 210 235 230 235 {lab=SD[3:0]}
N 210 250 230 250 {lab=D[255:0]}
N 190 270 210 270 {lab=OUT}
N 210 290 230 290 {lab=VDD,VSS}
N 620 210 640 210 {lab=D[255],D[191],D[127],D[63],D[254],D[190],D[126],D[62],D[253],D[189],D[125],D[61],D[252],D[188],D[124],D[60],D[251],D[187],D[123],D[59],D[250],D[186],D[122],D[58],D[249],D[185],D[121],D[57],D[248],D[184],D[120],D[56],D[247],D[183],D[119],D[55],D[246],D[182],D[118],D[54],D[245],D[181],D[117],D[53],D[244],D[180],D[116],D[52],D[243],D[179],D[115],D[51],D[242],D[178],D[114],D[50],D[241],D[177],D[113],D[49],D[240],D[176],D[112],D[48],D[239],D[175],D[111],D[47],D[238],D[174],D[110],D[46],D[237],D[173],D[109],D[45],D[236],D[172],D[108],D[44],D[235],D[171],D[107],D[43],D[234],D[170],D[106],D[42],D[233],D[169],D[105],D[41],D[232],D[168],D[104],D[40],D[231],D[167],D[103],D[39],D[230],D[166],D[102],D[38],D[229],D[165],D[101],D[37],D[228],D[164],D[100],D[36],D[227],D[163],D[99],D[35],D[226],D[162],D[98],D[34],D[225],D[161],D[97],D[33],D[224],D[160],D[96],D[32],D[223],D[159],D[95],D[31],D[222],D[158],D[94],D[30],D[221],D[157],D[93],D[29],D[220],D[156],D[92],D[28],D[219],D[155],D[91],D[27],D[218],D[154],D[90],D[26],D[217],D[153],D[89],D[25],D[216],D[152],D[88],D[24],D[215],D[151],D[87],D[23],D[214],D[150],D[86],D[22],D[213],D[149],D[85],D[21],D[212],D[148],D[84],D[20],D[211],D[147],D[83],D[19],D[210],D[146],D[82],D[18],D[209],D[145],D[81],D[17],D[208],D[144],D[80],D[16],D[207],D[143],D[79],D[15],D[206],D[142],D[78],D[14],D[205],D[141],D[77],D[13],D[204],D[140],D[76],D[12],D[203],D[139],D[75],D[11],D[202],D[138],D[74],D[10],D[201],D[137],D[73],D[9],D[200],D[136],D[72],D[8],D[199],D[135],D[71],D[7],D[198],D[134],D[70],D[6],D[197],D[133],D[69],D[5],D[196],D[132],D[68],D[4],D[195],D[131],D[67],D[3],D[194],D[130],D[66],D[2],D[193],D[129],D[65],D[1],D[192],D[128],D[64],D[0]}
N 630 230 640 230 {lab=VDD,VSS}
N 620 190 640 190 {lab=SA[3:0]}
N 820 190 840 190 {lab=NA[63:0]}
N 1080 210 1100 210 {lab=NA[63],NA[47],NA[31],NA[15],NA[62],NA[46],NA[30],NA[14],NA[61],NA[45],NA[29],NA[13],NA[60],NA[44],NA[28],NA[12],NA[59],NA[43],NA[27],NA[11],NA[58],NA[42],NA[26],NA[10],NA[57],NA[41],NA[25],NA[9],NA[56],NA[40],NA[24],NA[8],NA[55],NA[39],NA[23],NA[7],NA[54],NA[38],NA[22],NA[6],NA[53],NA[37],NA[21],NA[5],NA[52],NA[36],NA[20],NA[4],NA[51],NA[35],NA[19],NA[3],NA[50],NA[34],NA[18],NA[2],NA[49],NA[33],NA[17],NA[1],NA[48],NA[32],NA[16],NA[0]}
N 1090 230 1100 230 {lab=VDD,VSS}
N 1080 190 1100 190 {lab=SB[3:0]}
N 1280 190 1300 190 {lab=NB[15:0]}
N 620 350 640 350 {lab=NB[15],NB[11],NB[7],NB[3],NB[14],NB[10],NB[6],NB[2],NB[13],NB[9],NB[5],NB[1],NB[12],NB[8],NB[4],NB[0]}
N 630 370 640 370 {lab=VDD,VSS}
N 620 330 640 330 {lab=SC[3:0]}
N 820 330 840 330 {lab=NC[3:0]}
N 1080 350 1100 350 {lab=NC[3:0]}
N 1090 370 1100 370 {lab=VDD,VSS}
N 1080 330 1100 330 {lab=SD[3:0]}
N 1280 330 1300 330 {lab=OUT}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 210 190 0 0 {name=p1 lab=SA[3:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 190 0 1 {name=g1 lab=SA[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 205 0 0 {name=p2 lab=SB[3:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 205 0 1 {name=g2 lab=SB[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 220 0 0 {name=p3 lab=SC[3:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 220 0 1 {name=g3 lab=SC[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 235 0 0 {name=p4 lab=SD[3:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 235 0 1 {name=g4 lab=SD[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 210 250 0 0 {name=p5 lab=D[255:0] pinnumber=0}
C {custom_devs/lab1_pin.sym} 230 250 0 1 {name=g5 lab=D[255:0] pinnumber=1}
C {custom_devs/opin.sym} 210 270 0 0 {name=p6 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 190 270 0 0 {name=g6 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 210 290 0 0 {name=p7 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab_pin2.sym} 230 290 0 1 {name=g7 lab=VDD,VSS pinnumber=1}
C {km_lib/sym/KM_MX_4X1.sym} 640 160 0 0 {name=MXA[63:0] spiceprefix=X}
C {cnvrt_lib/sym/LAB_PIN_DISP.sym} 620 210 0 0 {name=g8 lab=D[255],D[191],D[127],D[63],D[254],D[190],D[126],D[62],D[253],D[189],D[125],D[61],D[252],D[188],D[124],D[60],D[251],D[187],D[123],D[59],D[250],D[186],D[122],D[58],D[249],D[185],D[121],D[57],D[248],D[184],D[120],D[56],D[247],D[183],D[119],D[55],D[246],D[182],D[118],D[54],D[245],D[181],D[117],D[53],D[244],D[180],D[116],D[52],D[243],D[179],D[115],D[51],D[242],D[178],D[114],D[50],D[241],D[177],D[113],D[49],D[240],D[176],D[112],D[48],D[239],D[175],D[111],D[47],D[238],D[174],D[110],D[46],D[237],D[173],D[109],D[45],D[236],D[172],D[108],D[44],D[235],D[171],D[107],D[43],D[234],D[170],D[106],D[42],D[233],D[169],D[105],D[41],D[232],D[168],D[104],D[40],D[231],D[167],D[103],D[39],D[230],D[166],D[102],D[38],D[229],D[165],D[101],D[37],D[228],D[164],D[100],D[36],D[227],D[163],D[99],D[35],D[226],D[162],D[98],D[34],D[225],D[161],D[97],D[33],D[224],D[160],D[96],D[32],D[223],D[159],D[95],D[31],D[222],D[158],D[94],D[30],D[221],D[157],D[93],D[29],D[220],D[156],D[92],D[28],D[219],D[155],D[91],D[27],D[218],D[154],D[90],D[26],D[217],D[153],D[89],D[25],D[216],D[152],D[88],D[24],D[215],D[151],D[87],D[23],D[214],D[150],D[86],D[22],D[213],D[149],D[85],D[21],D[212],D[148],D[84],D[20],D[211],D[147],D[83],D[19],D[210],D[146],D[82],D[18],D[209],D[145],D[81],D[17],D[208],D[144],D[80],D[16],D[207],D[143],D[79],D[15],D[206],D[142],D[78],D[14],D[205],D[141],D[77],D[13],D[204],D[140],D[76],D[12],D[203],D[139],D[75],D[11],D[202],D[138],D[74],D[10],D[201],D[137],D[73],D[9],D[200],D[136],D[72],D[8],D[199],D[135],D[71],D[7],D[198],D[134],D[70],D[6],D[197],D[133],D[69],D[5],D[196],D[132],D[68],D[4],D[195],D[131],D[67],D[3],D[194],D[130],D[66],D[2],D[193],D[129],D[65],D[1],D[192],D[128],D[64],D[0] pinnumber=1 display="D[k+192,k+128,k+64,k], k=63:0"}
C {custom_devs/lab_pin2.sym} 630 230 0 0 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 190 0 0 {name=g10 lab=SA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 190 0 1 {name=g11 lab=NA[63:0] pinnumber=1}
C {km_lib/sym/KM_MX_4X1.sym} 1100 160 0 0 {name=MXB[15:0] spiceprefix=X}
C {cnvrt_lib/sym/LAB_PIN_DISP.sym} 1080 210 0 0 {name=g12 lab=NA[63],NA[47],NA[31],NA[15],NA[62],NA[46],NA[30],NA[14],NA[61],NA[45],NA[29],NA[13],NA[60],NA[44],NA[28],NA[12],NA[59],NA[43],NA[27],NA[11],NA[58],NA[42],NA[26],NA[10],NA[57],NA[41],NA[25],NA[9],NA[56],NA[40],NA[24],NA[8],NA[55],NA[39],NA[23],NA[7],NA[54],NA[38],NA[22],NA[6],NA[53],NA[37],NA[21],NA[5],NA[52],NA[36],NA[20],NA[4],NA[51],NA[35],NA[19],NA[3],NA[50],NA[34],NA[18],NA[2],NA[49],NA[33],NA[17],NA[1],NA[48],NA[32],NA[16],NA[0] pinnumber=1 display="NA[k+48,k+32,k+16,k], k=15:0"}
C {custom_devs/lab_pin2.sym} 1090 230 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 190 0 0 {name=g14 lab=SB[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1300 190 0 1 {name=g15 lab=NB[15:0] pinnumber=1}
C {km_lib/sym/KM_MX_4X1.sym} 640 300 0 0 {name=MXC[3:0] spiceprefix=X}
C {cnvrt_lib/sym/LAB_PIN_DISP.sym} 620 350 0 0 {name=g16 lab=NB[15],NB[11],NB[7],NB[3],NB[14],NB[10],NB[6],NB[2],NB[13],NB[9],NB[5],NB[1],NB[12],NB[8],NB[4],NB[0] pinnumber=1 display="NB[k+12,k+8,k+4,k], k=3:0"}
C {custom_devs/lab_pin2.sym} 630 370 0 0 {name=g17 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 330 0 0 {name=g18 lab=SC[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 330 0 1 {name=g19 lab=NC[3:0] pinnumber=1}
C {km_lib/sym/KM_MX_4X1.sym} 1100 300 0 0 {name=MXD spiceprefix=X}
C {custom_devs/lab1_pin.sym} 1080 350 0 0 {name=g20 lab=NC[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 370 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 330 0 0 {name=g22 lab=SD[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1300 330 0 1 {name=g23 lab=OUT pinnumber=1}
