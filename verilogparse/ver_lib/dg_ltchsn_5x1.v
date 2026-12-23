`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltchsn_5x1 (d,sn,init,cp,cn,qp,vdd,vss);
	input d,sn,init,cp,cn;
	output qp;
	input vdd,vss;
	reg str;
	
	initial
		begin
	  	str = 0;
		end

   always @(init)
		begin
	  	str <= #(`L6_C2Q*`DLY_MLTPLY) ~sn;
		end

	always @(d or cp or cn or init)
		begin
		if (init)
			begin
			str <= #(`L6_C2Q*`DLY_MLTPLY) ~sn;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L6_C2Q*`DLY_MLTPLY) d;
			end
		end

	assign qp = str;

endmodule
