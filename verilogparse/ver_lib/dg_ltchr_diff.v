`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ltchr_diff (dp,dn,r,cp,cn,qop,qon,vdd,vss);
	input dp,dn,r,cp,cn;
	output qop,qon;
	input vdd,vss;
	
	reg qp, qn;

	assign qop = qp;
	assign qon = qn;

	specify 
		(cp,cn,dp,dn *> qop) = (40 * `DLY_MLTPLY);
		(cp,cn,dp,dn *> qon) = (40 * `DLY_MLTPLY);
	endspecify

	initial
		begin

		qp = 0;
		qn = 0;
		end

	always @(r)
		begin
		if (r)
			begin
			#(20 * `DLY_MLTPLY)
			assign qp = 0;
			assign qn = 1;
			end
		else
			begin
			deassign qp;
			deassign qn;
			end
		end

	always @(dp or cp or dn or cn) begin
		if (cp & ~cn) begin
			qp <= dp;
			qn <= ~dp;
		end
	end

endmodule
