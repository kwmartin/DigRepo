`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dlus_6x2 (u,l,li,d,s,cp,qop,qon,vdd,vss);
input u,l,li,d,s,cp,vdd,vss;
output qop,qon;
reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(cp, u, l, li, d, s *> qop, qon) = (`DLUS_C2Q*`DLY_MLTPLY);
	endspecify

	initial
	  begin
		qp = 1;
		qn = 0;
	  end

	always @(s)
		begin
		if (s)
			begin
			assign qp= 1;
			assign qn = 0;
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
			qp = 1;
			qn = 0;
			end
		else
			if (s)
				begin
				qp <= 1;
				qn <= 0;
				end
			else
				begin
				qp <= u ? (l ? li : d) : qp;
				qn <= u ? (l ? ~li : ~d) : qn;
				end
		end

endmodule
