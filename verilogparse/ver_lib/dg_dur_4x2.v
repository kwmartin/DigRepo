`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dur_4x2 (u,d,r,cp,qop,qon,vdd,vss);
input u,d,r,cp,vdd,vss;
output qop,qon;

reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(cp, u, d, r *> qop, qon) = (`JKDUR_C2Q*`DLY_MLTPLY);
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

   always @(negedge cp)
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
				qp <= u ? d : qp;
				qn <= u ? ~d : qn;
				end
		end

endmodule
