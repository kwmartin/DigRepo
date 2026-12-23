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
  always begin
    if(n ==0)
      begin
        ${clkNm} = ${initVal};
        #${delay};
      end
    if(n >= ${nmbPers}*2) $$finish;
    n = n + 1;
    #${halfPer};
    ${clkNm} = !${clkNm};
  end
'''

inSpcs = \
'''
  integer n = 0;
  integer dsplyFile;

  initial begin
    $$dumpfile("${vcdFile}");
    $$dumpvars(0, ${dumpModule});
    dsplyFile = $$fopen("${displayFile}", "w");
    $$display(${headerStr});
    $$fdisplay(dsplyFile, ${headerStr});
  ${specLines}
    #${endTime}
    $$finish;
  end
'''

displayLoop = \
'''
  always begin
    #${dsplyIncr};
  ${dsplyLines}
  end
'''