`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltchs_4x1 (d,s,cp,cn,qp,vdd,vss);
	input d,s,cp,cn;
	output qp;
	input vdd,vss;
	
	reg str;

	initial
		begin
		str = 1;
		end

   always @(s)
		begin
		if (s)
			begin			
	  		str <= #(`L3_C2Q*`DLY_MLTPLY) 1;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L3_C2Q*`DLY_MLTPLY) d;
			end
		end

	always @(d or cp or cn)
		begin
		if (s)
			begin
			str <= #(`L2_C2Q*`DLY_MLTPLY) 1;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L3_C2Q*`DLY_MLTPLY) d;
			end
		end

	assign qp = str;

endmodule
