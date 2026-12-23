`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltchr_4x1 (d,r,cp,cn,qp,vdd,vss);
	input d,r,cp,cn;
	output qp;
	input vdd,vss;
	
	reg str;

	initial
		begin
		str = 0;
		end

   always @(r)
		begin
		if (r)
			begin			
	  		str <= #(`L2_C2Q*`DLY_MLTPLY) 0;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L2_C2Q*`DLY_MLTPLY) d;
			end
		end

	always @(d or cp or cn)
		begin
		if (r)
			begin
			str <= #(`L2_C2Q*`DLY_MLTPLY) 0;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L2_C2Q*`DLY_MLTPLY) d;
			end
		end

	assign qp = str;

endmodule
