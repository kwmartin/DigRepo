`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_tdur_6x2 (u,l,d,t,r,cp,qop,qon,vdd,vss);
input u,l,d,t,r,cp,vdd,vss;
output qop,qon;

reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(cp, u, l, d, t, r *> qop, qon) = (`JKDUR_C2Q*`DLY_MLTPLY);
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

   always @(negedge cp or r)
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
				qp <= u ? (l ? d : (t?qn:qp)) : qp;
				qn <= u ? (l ? ~d : (t?qp:qn)) : qn;
				end
		end

endmodule
