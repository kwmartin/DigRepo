`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltch_3x1 (d,cp,cn,qp,vdd,vss);
	input d,cp,cn;
	output qp;
	input vdd,vss;
	
	reg qp;

	specify 
		(cp,cn,d *> qp) = (`L1_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		end

	always @(d or cp or cn) begin
		if (cp & ~cn) begin
			qp <= d;
		end
	end

endmodule
