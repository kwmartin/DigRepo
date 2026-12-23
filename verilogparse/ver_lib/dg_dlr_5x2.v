`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dlr_5x2 (l,d1,d2,r,cp,qop,qon,vdd,vss);
input l,d1,d2,r,cp,vdd,vss;
output qop,qon;
reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(cp, l, d1, d2, r *> qop, qon) = (`DLR_C2Q*`DLY_MLTPLY);
	endspecify

	initial
	  begin
		qp = 0;
		qn = 1;
	  	end

	always @(r)
		begin
		if (r)
			begin
			assign qp = 0;
			assign qn = 1;
			end
		else
			begin
			deassign qp;
			deassign qn;
			end
		end

	always @(negedge cp or posedge r)
		begin
		if ($time < `INIT_TIME)
			begin
			qp = 0;
			qn = 1;
			end
		else
			if (r)
				begin
				qp <= 0;
				qn <= 1;
				end
			else
				begin
				qp <= l ? d2 : d1;
				qn <= l ? ~d2 : ~d1;
				end
		end

endmodule
