`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dlux_7x2 (u,l,li,d,init,i_d,cp,qop,qon,vdd,vss);
input u,l,li,d,init,i_d,cp,vdd,vss;
output qop,qon;

reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(cp, u, l, li, d, init, i_d *> qop, qon) = (`DLUR_C2Q*`DLY_MLTPLY);
	endspecify

	initial
	  begin
		qp = 0;
		qn = 1;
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

   always @(negedge cp or init or i_d)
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
				qp <= u ? (l ? li : d) : qp;
				qn <= u ? (l ? ~li : ~d) : qn;
				end
		end

endmodule
