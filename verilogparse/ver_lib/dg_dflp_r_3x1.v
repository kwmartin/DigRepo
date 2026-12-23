`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dflp_r_3x1 (d,r,cp,cn,qop,qon,vdd,vss);
input d,r,cp,cn,vdd,vss;
output qop,qon;
reg qp,qn;

assign qop = qp;
assign qon = qn;

	initial
	  begin
		qp = 0;
		qn = 1;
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

	always @(negedge cp)
		begin
			qp <= #(75 * `DLY_MLTPLY) d; // non-blocking assignment occur simultaneously
			qn <= #(75 * `DLY_MLTPLY) ~d;
		end

endmodule
