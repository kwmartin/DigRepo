modDef = \
'''
module top
  (
  );
'''

modEnd = \
'''
endmodule
'''

clkTmplt = \
'''
  integer n=0;
  always begin
    if(n ==0)
      begin
        ${clkNm} = ${initVal};
        #${delay};
      end
    if(n >= ${nmbPers}*2)
      begin
        $$display("*-* All Finished *-*");
        $$display("AT FINISH: time is %0t", $$time);
        $$finish;
      end
    n = n + 1;
    #${halfPer};
    ${clkNm} = !${clkNm};
  end
'''

dumpBlk = \
'''
  initial begin
    $$dumpfile("${vcdFile}");
    $$dumpvars(0, ${dumpModule});
  end
'''

inSpcs = \
'''
  initial begin
${specLines}
    #${endTime}
    $$finish;
  end
'''

codeLoop = \
'''
  integer cnt;
  initial begin
    ${var} = ${varInit};
    for (cnt=0; cnt<${nmbIters}; cnt = cnt+1) begin
      ${var} = ${var} + ${varIncr};
      #${timeIncr};
    end
    $$finish;
  end
'''

codeLoopConcat = \
'''
  integer count;
  assign {${concats}} = count;
  integer cnt;
  initial begin
    count = ${varInit};
    for (cnt=0; cnt<${nmbIters}; cnt = cnt+1) begin
      count = count + ${varIncr};
      #${timeIncr};
    end
    $$finish;
  end
'''

dsplyLinesTmplt = \
'    $$display(${fmt}, ${vals});\n' \
'    $$fdisplay(dsplyFile, ${fmt}, ${vals});'

fdsplyLineTmplt = \
'    $$fdisplay(dsplyFile, ${fmt}, ${vals});'

displayLoop = \
'''
  integer dsplyFile;
  initial begin
    $$timeformat (-9, 3, " ns.", 5);
    dsplyFile = $$fopen("${displayFile}", "w");
    $$display(${headerStr});
    $$fdisplay(dsplyFile, ${headerStr});
  end

  always begin
    #${dsplyIncr};
${dsplyLines}
  end
'''

saveLoop = \
'''
  integer dsplyFile;
  initial begin
    dsplyFile = $$fopen("${displayFile}", "w");
  end

  always begin
    #${dsplyIncr};
${dsplyLines}
  end
'''

inCmd = \
'''
${ntLstDir}${base}_tb.v
${extraVerilog}-y ${cellLib}
-y ${verLib}
-y ${projDir}
+libdir-nocase+${verLib}
+incdir+${cellLib}
+incdir+${verLib}
+incdir+${libDir}
+incdir+${instDir}
-l ${verLib}diglib28_vl.v
-l ${verLib}cstm_diglib28_vl.v
+timescale+1ps/1fs
'''

# iverilog's warnings (port width mismatches, implicit nets) also go to ${base}_tb.iverilog.log,
# which SimLib's run_sim_ui.py shows in its warning dialog (designer, 2026-11-14). They are still
# printed; vvp runs only when the compile succeeded. POSIX sh (os.system).
# -gspecify (designer, 2026-12-30): iverilog ignores `specify` blocks without it, and the flip-flop models give their
# clock-to-output delay there, so they switched in zero time; a register on a later buffered clock could then take the
# new value one period early (TST_QD_DDFS24, CLK[1:4]).
runTmplt = \
'''iverilog -g2012 -gspecify -pfileline=1 -v -tvvp -Mall=${base}_tb.files -c ${in_files} -o${base}_tb.vvp 2>${base}_tb.iverilog.log; st=$$?; cat ${base}_tb.iverilog.log >&2; [ $$st -eq 0 ] && vvp ${base}_tb.vvp && vcd2fst ${base}_tb.vcd ${base}_tb.fst && rm ${base}_tb.vvp'''
# makeTB.py --count-power DIR (plan ~/.claude/plans/i-would-like-to-sorted-cupcake-of-c4c27f9c-0de3-46c5-9434-990d7cc309c7.md):
# vvp writes the VCD into a FIFO that the Rust vcd_count reads while the simulation runs: it counts every net bit's
# changes per frame of periods into ${count_dir} (SimLib lib/count_chngs.py) and writes a VCD of only the kept
# (displayed) scopes and signals, which then takes the VCD's place for the viewer. No full VCD reaches the disk.
# If vvp fails, possibly before opening the dump, the counter is released by opening the FIFO once for writing.
# The run fails unless both vvp and the counter succeed. POSIX sh (os.system).
runCountTmplt = \
'''iverilog -g2012 -gspecify -pfileline=1 -v -tvvp -Mall=${base}_tb.files -c ${in_files} -o${base}_tb.vvp 2>${base}_tb.iverilog.log; st=$$?; cat ${base}_tb.iverilog.log >&2; [ $$st -eq 0 ] || exit $$st
rm -f ${base}_tb.vcd ${base}_tb.keep.vcd; mkfifo ${base}_tb.vcd || exit 1
${vcd_count} ${base}_tb.vcd ${count_dir} --per ${per} --start ${start} --frame ${frame} --keep ${keep_file} --keep-vcd ${base}_tb.keep.vcd & cpid=$$!
vvp ${base}_tb.vvp; vst=$$?
[ $$vst -eq 0 ] || { kill -0 $$cpid 2>/dev/null && timeout 5 sh -c ': > ${base}_tb.vcd' 2>/dev/null; }
wait $$cpid; cst=$$?
rm -f ${base}_tb.vcd; [ -f ${base}_tb.keep.vcd ] && mv ${base}_tb.keep.vcd ${base}_tb.vcd
[ $$vst -eq 0 ] && [ $$cst -eq 0 ] && vcd2fst ${base}_tb.vcd ${base}_tb.fst && rm ${base}_tb.vvp'''
