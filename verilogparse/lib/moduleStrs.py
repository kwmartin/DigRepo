ModuleStrTmplt = '''BEGIN CIRCUIT $circNm
  BEGIN DECLARATIONS

$ioBuses

$circDcls

$gateDcls

  END DECLARATIONS;

  BEGIN CONNECTIONS

$connections

  END CONNECTIONS;
END CIRCUIT;
'''

InBusStrTmplt = '''
    INPUT $inputBs;
'''

OutBusStrTmplt = '''
    OUTPUT $outBs;
'''

InOutBusStrTmplt = '''
    _3STATE $inOutBs;
'''

inSpecTmplt = '$nmSpec $repSpec $inBsSpec'

outSpecTmplt = '$nmSpec $repSpec $outBsSpec'

connectSpecTmplt = '    $inputSpec = $outputSpec'
