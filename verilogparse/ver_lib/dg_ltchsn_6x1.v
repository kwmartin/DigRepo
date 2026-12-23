`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltchsn_6x1 (d,sn,init,initn,cp,cn,qp,vdd,vss);
	input d,sn,init,initn,cp,cn;
	output qp;
	input vdd,vss;
	
	reg str;
	initial
		begin
		str = 0;
		end

   always @(init)
		begin
	  	str <= #(`L5_C2Q*`DLY_MLTPLY) ~sn;
		end

	always @(d or cp or cn)
		begin
		if (init)
			begin
			str <= #(`L5_C2Q*`DLY_MLTPLY) ~sn;
			end
		else
			begin
			if (cp & ~cn) str <= #(`L5_C2Q*`DLY_MLTPLY) d;
			end
		end

	assign qp = str;

endmodule
