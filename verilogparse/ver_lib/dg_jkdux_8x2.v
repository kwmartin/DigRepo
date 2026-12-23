`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_jkdux_8x2 (u,l,d,j,k,q0,init,clk,qop,qon,vdd,vss);
input u,l,d,j,k,q0,init,clk,vdd,vss;
output qop,qon;

reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(u,l,d,j,k,q0,init,clk *> qop, qon) = (`JKDUX_C2Q*`DLY_MLTPLY);
	endspecify

	initial
	  begin
		qp = 0;
		qn = 1;
	  end

	always @(init)
		begin
		if (init)
			begin
			assign qp = q0;
			assign qn = ~q0;
			end
		else
			begin
			deassign qp;
			deassign qn;
			end
		end

   always @(negedge clk)
   		begin
		if ($time < `INIT_TIME)
			begin
			qp = q0;
			qn = ~q0;
			end
		else
			if (init)
				begin
				qp <= q0;
				qn <= ~q0;
				end
			else
				begin
				qp <= u ? (l ? d : (qp?~k:j)) : qp;
				qn <= u ? (l ? ~d : (qp?k:~j)) : qn;
				end
		end

endmodule
