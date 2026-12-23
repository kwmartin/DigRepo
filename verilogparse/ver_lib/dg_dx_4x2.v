`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dx_4x2 (d,init,i_d,cp,qop,qon,vdd,vss);
input d,init,i_d,cp,vdd,vss;
output qop,qon;

reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(cp, d, init, i_d *> qop, qon) = (`DX_C2Q*`DLY_MLTPLY);
	endspecify

	initial
	  begin
		qp = i_d;
		qn = ~i_d;
	  end

	always @(init or i_d)
		begin
		if (init)
			begin
			assign qp = i_d;
			assign qn = ~i_d;
			end
		else
			begin
			deassign qp;
			deassign qn;
			end
		end

   always @(negedge cp or init)
   		begin
		if ($time < `INIT_TIME)
			begin
			qp = i_d;
			qn = ~i_d;
			end
		else
			if (init)
				begin
				qp <= i_d;
				qn <= ~i_d;
				end
			else
				begin
				qp <= d;
				qn <= ~d;
				end
		end

endmodule
