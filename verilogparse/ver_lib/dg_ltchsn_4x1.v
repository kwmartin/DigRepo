`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltchsn_4x1 (d,sn,cp,cn,qp,vdd,vss);
	input d,sn,cp,cn;
	output qp;
	input vdd,vss;
	
	reg str;
	wire s_n;
	assign s_n = sn;

	initial
		begin
		str = 1;
		end

   always @(s_n)
		begin
		if (~s_n)
			begin
			
	  		str <= #(`L4_C2Q*`DLY_MLTPLY) 1;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L4_C2Q*`DLY_MLTPLY) d;
			end
		end

	always @(d or cp or cn)
		begin
		if (~s_n)
			begin
			str <= #(`L4_C2Q*`DLY_MLTPLY) 1;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L4_C2Q*`DLY_MLTPLY) d;
			end
		end

	assign qp = str;

endmodule
