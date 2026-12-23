`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltchr_3x1 (d,r,cp,qp,vdd,vss);
	input d,r,cp;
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
			if (cp) str <= #(`L2_C2Q*`DLY_MLTPLY) d;
			end
		end

	always @(d or cp)
		begin
		if (r)
			begin
			str <= #(`L2_C2Q*`DLY_MLTPLY) 0;
			end
		else
			begin
			if (cp) str <= #(`L2_C2Q*`DLY_MLTPLY) d;
			end
		end

	assign qp = str;

endmodule
