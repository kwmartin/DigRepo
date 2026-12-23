`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_jks_5x2 (j,k,s,cp,cn,qop,qon,vdd,vss);
input j,k,s,cp,cn,vdd,vss;
output qop,qon;
reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(cp, cn, j, k, s *> qop, qon) = (`JKS_C2Q*`DLY_MLTPLY);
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
			qp = 0;
			qn = 1;
			end
		else
			if (s)
				begin
				qp <= 1;
				qn <= 0;
				end
			else
				begin
				qp <= qp?~k:j;
				qn <= qp?k:~j;
				end
		end

endmodule
