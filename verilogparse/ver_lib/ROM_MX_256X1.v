`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sch/ROM_MX_256X1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sym/ROM_MX_256X1.sym

module ROM_MX_256X1
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [3:0] SA,
  input wire [3:0] SB,
  input wire [3:0] SC,
  input wire [3:0] SD,
  input wire [255:0] D,
  output wire OUT,
  input wire VDD,VSS
);
wire [63:0] NA ;
wire [15:0] NB ;
wire [3:0] NC ;

DG_MX_4X1 #( .circuit( "async" ) )  MXA_63 (  SA[3:0]   ,   { D[255],D[191],D[127],D[63]}    ,  NA[63]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_62 (  SA[3:0]   ,   { D[254],D[190],D[126],D[62]}    ,  NA[62]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_61 (  SA[3:0]   ,   { D[253],D[189],D[125],D[61]}    ,  NA[61]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_60 (  SA[3:0]   ,   { D[252],D[188],D[124],D[60]}    ,  NA[60]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_59 (  SA[3:0]   ,   { D[251],D[187],D[123],D[59]}    ,  NA[59]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_58 (  SA[3:0]   ,   { D[250],D[186],D[122],D[58]}    ,  NA[58]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_57 (  SA[3:0]   ,   { D[249],D[185],D[121],D[57]}    ,  NA[57]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_56 (  SA[3:0]   ,   { D[248],D[184],D[120],D[56]}    ,  NA[56]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_55 (  SA[3:0]   ,   { D[247],D[183],D[119],D[55]}    ,  NA[55]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_54 (  SA[3:0]   ,   { D[246],D[182],D[118],D[54]}    ,  NA[54]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_53 (  SA[3:0]   ,   { D[245],D[181],D[117],D[53]}    ,  NA[53]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_52 (  SA[3:0]   ,   { D[244],D[180],D[116],D[52]}    ,  NA[52]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_51 (  SA[3:0]   ,   { D[243],D[179],D[115],D[51]}    ,  NA[51]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_50 (  SA[3:0]   ,   { D[242],D[178],D[114],D[50]}    ,  NA[50]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_49 (  SA[3:0]   ,   { D[241],D[177],D[113],D[49]}    ,  NA[49]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_48 (  SA[3:0]   ,   { D[240],D[176],D[112],D[48]}    ,  NA[48]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_47 (  SA[3:0]   ,   { D[239],D[175],D[111],D[47]}    ,  NA[47]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_46 (  SA[3:0]   ,   { D[238],D[174],D[110],D[46]}    ,  NA[46]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_45 (  SA[3:0]   ,   { D[237],D[173],D[109],D[45]}    ,  NA[45]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_44 (  SA[3:0]   ,   { D[236],D[172],D[108],D[44]}    ,  NA[44]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_43 (  SA[3:0]   ,   { D[235],D[171],D[107],D[43]}    ,  NA[43]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_42 (  SA[3:0]   ,   { D[234],D[170],D[106],D[42]}    ,  NA[42]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_41 (  SA[3:0]   ,   { D[233],D[169],D[105],D[41]}    ,  NA[41]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_40 (  SA[3:0]   ,   { D[232],D[168],D[104],D[40]}    ,  NA[40]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_39 (  SA[3:0]   ,   { D[231],D[167],D[103],D[39]}    ,  NA[39]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_38 (  SA[3:0]   ,   { D[230],D[166],D[102],D[38]}    ,  NA[38]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_37 (  SA[3:0]   ,   { D[229],D[165],D[101],D[37]}    ,  NA[37]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_36 (  SA[3:0]   ,   { D[228],D[164],D[100],D[36]}    ,  NA[36]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_35 (  SA[3:0]   ,   { D[227],D[163],D[99],D[35]}    ,  NA[35]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_34 (  SA[3:0]   ,   { D[226],D[162],D[98],D[34]}    ,  NA[34]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_33 (  SA[3:0]   ,   { D[225],D[161],D[97],D[33]}    ,  NA[33]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_32 (  SA[3:0]   ,   { D[224],D[160],D[96],D[32]}    ,  NA[32]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_31 (  SA[3:0]   ,   { D[223],D[159],D[95],D[31]}    ,  NA[31]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_30 (  SA[3:0]   ,   { D[222],D[158],D[94],D[30]}    ,  NA[30]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_29 (  SA[3:0]   ,   { D[221],D[157],D[93],D[29]}    ,  NA[29]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_28 (  SA[3:0]   ,   { D[220],D[156],D[92],D[28]}    ,  NA[28]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_27 (  SA[3:0]   ,   { D[219],D[155],D[91],D[27]}    ,  NA[27]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_26 (  SA[3:0]   ,   { D[218],D[154],D[90],D[26]}    ,  NA[26]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_25 (  SA[3:0]   ,   { D[217],D[153],D[89],D[25]}    ,  NA[25]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_24 (  SA[3:0]   ,   { D[216],D[152],D[88],D[24]}    ,  NA[24]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_23 (  SA[3:0]   ,   { D[215],D[151],D[87],D[23]}    ,  NA[23]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_22 (  SA[3:0]   ,   { D[214],D[150],D[86],D[22]}    ,  NA[22]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_21 (  SA[3:0]   ,   { D[213],D[149],D[85],D[21]}    ,  NA[21]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_20 (  SA[3:0]   ,   { D[212],D[148],D[84],D[20]}    ,  NA[20]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_19 (  SA[3:0]   ,   { D[211],D[147],D[83],D[19]}    ,  NA[19]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_18 (  SA[3:0]   ,   { D[210],D[146],D[82],D[18]}    ,  NA[18]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_17 (  SA[3:0]   ,   { D[209],D[145],D[81],D[17]}    ,  NA[17]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_16 (  SA[3:0]   ,   { D[208],D[144],D[80],D[16]}    ,  NA[16]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_15 (  SA[3:0]   ,   { D[207],D[143],D[79],D[15]}    ,  NA[15]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_14 (  SA[3:0]   ,   { D[206],D[142],D[78],D[14]}    ,  NA[14]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_13 (  SA[3:0]   ,   { D[205],D[141],D[77],D[13]}    ,  NA[13]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_12 (  SA[3:0]   ,   { D[204],D[140],D[76],D[12]}    ,  NA[12]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_11 (  SA[3:0]   ,   { D[203],D[139],D[75],D[11]}    ,  NA[11]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_10 (  SA[3:0]   ,   { D[202],D[138],D[74],D[10]}    ,  NA[10]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_9 (  SA[3:0]   ,   { D[201],D[137],D[73],D[9]}    ,  NA[9]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_8 (  SA[3:0]   ,   { D[200],D[136],D[72],D[8]}    ,  NA[8]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_7 (  SA[3:0]   ,   { D[199],D[135],D[71],D[7]}    ,  NA[7]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_6 (  SA[3:0]   ,   { D[198],D[134],D[70],D[6]}    ,  NA[6]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_5 (  SA[3:0]   ,   { D[197],D[133],D[69],D[5]}    ,  NA[5]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_4 (  SA[3:0]   ,   { D[196],D[132],D[68],D[4]}    ,  NA[4]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_3 (  SA[3:0]   ,   { D[195],D[131],D[67],D[3]}    ,  NA[3]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_2 (  SA[3:0]   ,   { D[194],D[130],D[66],D[2]}    ,  NA[2]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_1 (  SA[3:0]   ,   { D[193],D[129],D[65],D[1]}    ,  NA[1]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXA_0 (  SA[3:0]   ,   { D[192],D[128],D[64],D[0]}    ,  NA[0]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_15 (  SB[3:0]   ,   { NA[63],NA[47],NA[31],NA[15]}    ,  NB[15]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_14 (  SB[3:0]   ,   { NA[62],NA[46],NA[30],NA[14]}    ,  NB[14]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_13 (  SB[3:0]   ,   { NA[61],NA[45],NA[29],NA[13]}    ,  NB[13]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_12 (  SB[3:0]   ,   { NA[60],NA[44],NA[28],NA[12]}    ,  NB[12]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_11 (  SB[3:0]   ,   { NA[59],NA[43],NA[27],NA[11]}    ,  NB[11]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_10 (  SB[3:0]   ,   { NA[58],NA[42],NA[26],NA[10]}    ,  NB[10]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_9 (  SB[3:0]   ,   { NA[57],NA[41],NA[25],NA[9]}    ,  NB[9]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_8 (  SB[3:0]   ,   { NA[56],NA[40],NA[24],NA[8]}    ,  NB[8]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_7 (  SB[3:0]   ,   { NA[55],NA[39],NA[23],NA[7]}    ,  NB[7]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_6 (  SB[3:0]   ,   { NA[54],NA[38],NA[22],NA[6]}    ,  NB[6]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_5 (  SB[3:0]   ,   { NA[53],NA[37],NA[21],NA[5]}    ,  NB[5]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_4 (  SB[3:0]   ,   { NA[52],NA[36],NA[20],NA[4]}    ,  NB[4]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_3 (  SB[3:0]   ,   { NA[51],NA[35],NA[19],NA[3]}    ,  NB[3]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_2 (  SB[3:0]   ,   { NA[50],NA[34],NA[18],NA[2]}    ,  NB[2]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_1 (  SB[3:0]   ,   { NA[49],NA[33],NA[17],NA[1]}    ,  NB[1]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXB_0 (  SB[3:0]   ,   { NA[48],NA[32],NA[16],NA[0]}    ,  NB[0]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXC_3 (  SC[3:0]   ,   { NB[15],NB[11],NB[7],NB[3]}    ,  NC[3]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXC_2 (  SC[3:0]   ,   { NB[14],NB[10],NB[6],NB[2]}    ,  NC[2]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXC_1 (  SC[3:0]   ,   { NB[13],NB[9],NB[5],NB[1]}    ,  NC[1]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXC_0 (  SC[3:0]   ,   { NB[12],NB[8],NB[4],NB[0]}    ,  NC[0]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MXD (  SD[3:0]   ,  NC[3:0]   ,  OUT  ,   { VDD,VSS}    );
endmodule