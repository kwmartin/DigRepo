`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OSC_GF2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_OSC_GF2.sym

module KM_OSC_GF2
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire VOSC,
  input wire INIT,
  output wire [0:3] PHBP,
  output wire [0:3] PHBN,
  output wire RP,RN,
  output wire QP,QN,
  output wire OP,ON,
  input wire VDDA,VSSA
);
wire [3:0] PHN ;
wire [3:0] PHP ;
wire net1 ;

CAP #( .circuit( "async" ), .value( "10P" ) )  CBY (  net1  ,  VSSA  );
KM_4STG_OSC_GF #( .circuit( "async" ) )  OSC_0 (  INIT  ,  PHP[0:3]   ,  PHN[0:3]   ,   VOSC, VSSA    );
KM_4STG_OSC_GF #( .circuit( "async" ) )  OSC_1 (  INIT  ,  PHP[0:3]   ,  PHN[0:3]   ,   VOSC, VSSA    );
KM_4STG_OSC_GF #( .circuit( "async" ) )  OSC_2 (  INIT  ,  PHP[0:3]   ,  PHN[0:3]   ,   VOSC, VSSA    );
KM_4STG_OSC_GF #( .circuit( "async" ) )  OSC_3 (  INIT  ,  PHP[0:3]   ,  PHN[0:3]   ,   VOSC, VSSA    );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_0 (  PHP[0]  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_1 (  PHP[1]  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_2 (  PHP[2]  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_3 (  PHP[3]  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_4 (  PHN[0]  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_5 (  PHN[1]  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_6 (  PHN[2]  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "100F" ) )  CL_7 (  PHN[3]  ,  VSSA  );
KM_OSC_BFR_GF #( .circuit( "async" ) )  OSC_BFR (  PHP[0:3]   ,  PHN[0:3]   ,  PHBP[0:3]   ,  PHBN[0:3]   ,   VDDA, VSSA    );
EXOR_DIFF #( .circuit( "async" ) )  EXNOR1 (   PHBP[0], PHBN[0]    ,   PHBP[2], PHBN[2]    ,   RP, RN    ,   VDDA, VSSA    );
EXOR_DIFF #( .circuit( "async" ) )  EXNOR2 (   PHBP[1], PHBN[1]    ,   PHBP[3], PHBN[3]    ,   QP, QN    ,   VDDA, VSSA    );
EXOR_DIFF #( .circuit( "async" ) )  EXNOR3 (   RP, RN    ,   QP, QN    ,   OP, ON    ,   VDDA, VSSA    );
CAP #( .circuit( "async" ), .value( "2F" ) )  CL1_8 (  RP  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "2F" ) )  CL1_9 (  RN  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "2F" ) )  CL2_10 (  QP  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "2F" ) )  CL2_11 (  QN  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "1F" ) )  CL1_12 (  OP  ,  VSSA  );
CAP #( .circuit( "async" ), .value( "1F" ) )  CL1_13 (  ON  ,  VSSA  );
IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_0 ( 
 .N1( VOSC ),
 .N2( PHBP[0] )
);

IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_1 ( 
 .N1( VOSC ),
 .N2( PHBP[1] )
);

IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_2 ( 
 .N1( VOSC ),
 .N2( PHBP[2] )
);

IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_3 ( 
 .N1( VOSC ),
 .N2( PHBP[3] )
);

IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_4 ( 
 .N1( VOSC ),
 .N2( PHBN[0] )
);

IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_5 ( 
 .N1( VOSC ),
 .N2( PHBN[1] )
);

IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_6 ( 
 .N1( VOSC ),
 .N2( PHBN[2] )
);

IDC
#(
.DC ( 0.00048 ) ,
.AC ( 0 )
)
IBS_7 ( 
 .N1( VOSC ),
 .N2( PHBN[3] )
);

endmodule