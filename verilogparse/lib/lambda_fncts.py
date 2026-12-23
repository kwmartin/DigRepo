import sys, os
import json
import pdb
import jwt
import textwrap
import base64
import inspect
sys.path.insert(100,'/home/Dropbox/programming/Python/lib/')

from import_lib import import_filename
import_flnm = lambda fl_nm: import_filename(fl_nm)

from datetime import timedelta
from datetime import datetime
from dateutil.parser import parse
import time
from string import Template
#from PySide2.QtWidgets import QMessageBox
import pwd
from pbkdf2 import PBKDF2
#from mk_key import *
import traceback
import subprocess
# from PySide2.QtCore import *

from debug_helpers import pp

try:
    import lib.glbls as glbls
except:
    import glbls

from PySide6.QtCore import QDateTime, QDate, QTime

gtsrc = lambda fn: pp(inspect.getsource(fn))
gtsig = lambda fn: pp(inspect.signature(fn))
gtprms = lambda fn: pp(list(inspect.signature(fn).parameters.items()))
gtmbs = lambda o: pp(inspect.getmembers(o))
sg = lambda o: pp(inspect.signature(o))
dct = lambda o: pp(o.__dict__)

path_add = lambda indx, fn: sys.path.insert(indx,fn) if not fn in sys.path else sys.path
path_appnd = lambda fn: sys.path.insert(100,fn) if not fn in sys.path else sys.path

glbs = lambda : dict(sorted(glbls.__dict__.items(), key=lambda x: x[0]))
sdct = lambda dct: dict(sorted(dct.items(), key=lambda x: x[0]))

msleep = lambda tm : time.sleep(tm/1000)

# dbg =  lambda msg : glbls.logger.debug(msg)
sndDLst = lambda tblNm, dLst : glbls.MainWindow.client.sendDLst(tblNm, dLst)

dollars2Cents = lambda dollars : int(float(dollars.strip('$')) * 100.0)
dtTm2HrMnSc = lambda dtTm : (dtTm.time().minute(), dtTm.time().hour(), dtTm.time().second())
dtTm2MnDy = lambda dtTm : (dtTm.date().month(), dtTm.date().day())
getDtTm = lambda dtm : (dtm.date().toString(glbls.DATE_FORMAT), dtm.time().toString(glbls.TIME_FORMAT))
getStrDt = lambda qDt : qDt.toString(glbls.DATE_FORMAT)
getQDtm = lambda dtStr : QDateTime(parse(dtStr, default=datetime.now(), yearfirst = True))
getQDt = lambda dtStr : QDate().fromString(dtStr, 'yyyy-MM-dd')
getQTm = lambda tmStr : QTime().fromString(tmStr, 'HH:mm')
dtm2scnds =  lambda dtm : (dtm.hour * 60 + dtm.minute) * 60 + dtm.second
postErr = lambda errStr: glbls.MainWindow.postMsg('Error', errStr)

sp = lambda n: ' '*n
s2b = lambda str: str.encode('utf-8')
b2s = lambda byts: byts.decode('utf-8')
l2b = lambda lst: bytes(lst)
b2l = lambda byts: list(byts)
b2h = lambda byts: list(map(hex, b2l(byts)))
b2i = lambda x: int.from_bytes(x, byteorder="big")
i2b = lambda x: x.to_bytes(16, byteorder='big')
hx = lambda str : s2b(str).hex()
dsply = lambda byts: f"[{', '.join([f'{x:02x}'[0:2] for x in list(byts)])}]"
dict2Jstr = lambda dict: json.dumps(dict,separators=(',', ':'))
dict2Bytes = lambda dict: json.dumps(dict,separators=(',', ':')).encode('utf-8')
jstr2Dict = lambda jstr: json.loads(jstr)
jbytes2Dict = lambda jbyts: json.loads(jbyts.decode('utf-8'))
ascLst2Jstr = lambda lst: ''.join(chr(i) for i in lst)

#getItms = lambda wdgt_nm: mexpr1.match(wdgt_nm).groups()
GetTabWdgtNm = lambda self, indx, name : self.tabs[indx]['Map'][name]
GetBoxWdgtNm = lambda self, indx, name : self.boxes[indx]['Map'][name]
crntIndx = lambda self : self.tabwidget.currentIndex()
getTabSpc = lambda self: self.tabs[crntIndx(self)]
apiDct2Flds = lambda adct: [*adct['dct'].keys()]
getTabNm = lambda self: self.tabNames[self.tabwidget.currentIndex()]
getKey = lambda self, tbl, indx: self.slctDct[tbl]['Keys'][indx].currentText()
getOp = lambda self, tbl, indx: self.slctDct[tbl]['Ops'][indx].currentText()
getVal = lambda self, tbl, indx: self.slctDct[tbl]['Vals'][indx].text()
getLim = lambda self, tbl: self.slctDct[tbl]['Lim'].text()
getTmpltStr = lambda str, tbl: Template(str).substitute(tblNm = tbl)
getAllRcrds = lambda self, tblNm: self.client.getRecords(tblNm, [])

getTblKeys = lambda tblNm: glbls.MainWindow.apiFldsDct[tblNm]
getFormKeys = lambda self: [*self.entries[0].keys()]
getTm = lambda: datetime.now().time().isoformat(timespec = 'seconds')
getDt = lambda: datetime.now().date().isoformat()
getTmStmp = lambda: datetime.now().isoformat(sep=' ', timespec='seconds')
ascLst2Jstr = lambda lst: ''.join(chr(i) for i in lst)
getRcrd = lambda self, tblNm, id: self.client.getRecords(tblNm, [{'key': 'id', 'val': id, 'opr': '='}])[0]
getTblIndx = lambda self: glbls.MainWindow.tabIndxs[self.tblNm]
indx2TblNm = lambda indx: glbls.MainWindow.tabNames[indx]
#msgDialog = lambda self, ttl, msg_: QMessageBox.about(self, ttl, Template(glbls.msgStr).substitute(msg=msg_))
getBaseNm = lambda flNm: os.path.splitext(os.path.basename(flNm))[0]
lstClmn = lambda self: self.nmbClmns - 1

ms2Tm = lambda ms: time.ctime(float(ms)/1000.0)
strTm2s = lambda stm: time.mktime(time.strptime(stm, '%a %b %d %H:%M:%S %Y'))
strTm2ms = lambda stm: int(time.mktime(time.strptime(stm, '%a %b %d %H:%M:%S %Y'))*1000.0)
tm2str = lambda : time.asctime()
tm2str2 = lambda : datetime.now().strftime('%Y%m%d')
dt_tm = lambda: time.strftime('%Y-%m-%d_%H:%M:%S', time.localtime())
dt_tm2 = lambda: time.strftime('%Y-%m-%d_%H_%M_%S', time.localtime())
dtm = lambda str_tm: datetime.strptime(str_tm, '%Y-%m-%d %H:%M:%S')
now2DT = lambda : datetime.strptime(datetime.now().date().isoformat(), '%Y-%m-%d')
tst = lambda : print('hello')

cnt2Byts = lambda rtrn: (rtrn).to_bytes(4, 'big')
# dky = lambda dct: frozenset(dct.items())
# rcrdCacheKys = lambda : [dict(x) for x in tuple(glbls.TableWindow.rcrdCache)]
# lstCacheKy = lambda : rcrdCacheKys()[-1] if rcrdCacheKys() else None
# getCacheKy = lambda: list(lstCacheKy().items())[0]
dky = lambda dct: f'{dct}'
#getKy = lambda: getCacheKy() if glbls.rcrdCache else (None, None)
lstKy = lambda dct : tuple(dct)[-1] if tuple(dct) else None
popdLs = lambda lst: lst[0:-1]
getKyType = lambda self, tblNm, ky: self.client.fldsDct[tblNm].get(ky, None)
getKeyType = lambda self, ky: self.client.fldsDct[self.tblNm].get(ky, None)
gtKeyType = lambda tbl_nm, ky: glbls.Client.fldsDct[tbl_nm].get(ky, None)
getApiDct = lambda client, tblNm: client.apiDcts[client.tblNms.index(tblNm)]
getApiKys = lambda client, tblNm: [ky for ky in getApiDct(client, tblNm)['dct'].keys()]
isEncrypt = lambda client, tblNm: getApiDct(client, tblNm).get('encrypt')

#breakpoint()

gtTyp = lambda key, obj: glbls.protoTyps[obj.DESCRIPTOR.fields_by_name[key].type]
gtPrfKys = lambda obj: obj.DESCRIPTOR.fields_by_name.keys()
gtMsgNms = lambda obj: [field.name for field in obj.DESCRIPTOR.fields]
usrId = lambda : 32767 - os.getuid()
lId2Uid = lambda lId: 32767 - lId
#fndMd = lambda mdNm: imp.find_module(mdNm)
valInDct = lambda val, dct: val in dct.values
getUsrNm = lambda : pwd.getpwuid( os.getuid() )[ 0 ]
getPwTmElpsd = lambda pwDct: time.time() - strTm2s(pwDct['updtTm'])
gnrtKey = lambda psswd, salt: PBKDF2(psswd, salt).read(32)
#getMstrKy = lambda : getMstrPw()['key']
#getSvdPass = lambda : deCrypt2(getMstrKy(), getUsrPw(glbls.pwFile, glbls.usrNm)['password'])
prntEx = lambda etype, value, tb : traceback.print_exception(etype, value, tb)

byts2str = lambda byts : byts.decode("utf-8")
rnPrcs = lambda args : subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
rnPrcsOut = lambda args : byts2str(subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout)

dateColor = lambda clndr, dt : clndr.dateTextFormat(getQDt(dt)).background().color()
getEntry = lambda entry : glbls.MainWindow.tblWnds[-1].entries[-1][entry]
nmbRcrds = lambda self, tbl: self.client.getRcrdCnt(tbl)
mnthNmb = lambda : int((datetime.now()).strftime('%m'))

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)
get_flds = lambda client, tbl_nm: list(client.fldsDct[tbl_nm].keys())
get_jwt = lambda : jwt.decode(glbls.jwt_token, glbls.jwt_secret, algorithms=[glbls.ALGORITHM])
sort_gbls = lambda: sorted(glbls.__dict__.items())
# example slct: ('email', glbls.email, '=')
#get_id = lambda tbl_nm, slct: get_slcts(glbls.Client, tbl_nm, [slct], entries=['id'], aliases=['Id'])[0]['Id']
#get_fld = lambda tbl_nm, slct, fld: get_slcts(glbls.Client, tbl_nm, [slct], entries=[fld], aliases=['Id'])[0][fld]
indnt = lambda text, nmb_spcs: textwrap.indent(text, sp(nmb_spcs))
dednt = lambda text: textwrap.dedent(text)
indent = lambda text, nmb_spcs : textwrap.indent(textwrap.dedent(text), sp(nmb_spcs))
remov = lambda str, substr : str.replace(substr, '')
#get_prcrd = lambda client : get_slcts(glbls.Client, 'Patients', [('id', get_client_id(), '=')])[0]
b64enc = lambda byts: base64.b64encode(byts).decode('utf-8')
b64dcd = lambda b64str: base64.b64decode(b64str)
fn1 = lambda : print("Hello")
sbrun = lambda cmd: subprocess.run(cmd, check=True, capture_output=True, text=True)
millis = lambda : int(time.time()*1000)
msk = lambda n: ((1<<n) - 1)
i20 = lambda x: hex((~(x&((1<<20)-1)) + 1)&((1<<20)-1))
i24 = lambda x: hex((~(x&((1<<24)-1)) + 1)&((1<<24)-1))
iv = lambda x, n: hex((~(x&((1<<n)-1)) + 1)&((1<<n)-1))
fnd = lambda fn: print(f"({fn.__code__.co_filename}: {fn.__code__.co_firstlineno})")
hi = lambda x: hex(int(x))
hr = lambda x: hex(round(x))
bi = lambda x: bin(int(x))
br = lambda x: bin(round(x))

__all__ = ['GetBoxWdgtNm', 'GetTabWdgtNm', 'apiDct2Flds', 'ascLst2Jstr', 'b2i', 'b2l', 'b2h', 'b2s', 'byts2str', 'cnt2Byts', 'crntIndx', 'dateColor', 'dict2Bytes', 'dict2Jstr', 'dky', 'dollars2Cents', 'dtTm2HrMnSc', 'dtTm2MnDy', 'dtm2scnds', 'getAllRcrds', 'getApiDct', 'getApiKys', 'getBaseNm', 'getDt', 'getDtTm', 'getEntry', 'getFormKeys', 'getKey', 'getKeyType', 'gtKeyType', 'getKyType', 'getLim',  'getOp', 'getPwTmElpsd', 'getQDt', 'getQDtm', 'getQTm', 'getRcrd', 'getStrDt', 'getTabNm', 'getTabSpc', 'getTblIndx', 'getTblKeys', 'getTm', 'getTmStmp', 'getTmpltStr', 'getUsrNm', 'getVal', 'gnrtKey', 'gtMsgNms', 'gtPrfKys', 'gtTyp', 'hx', 'dsply', 'i2b', 'import_filename', 'import_flnm', 'indx2TblNm', 'isEncrypt', 'jbytes2Dict', 'jstr2Dict', 'l2b', 'lId2Uid', 'lstClmn', 'lstKy', 'mnthNmb', 'ms2Tm', 'msleep', 'nmbRcrds', 'parse', 'path_add', 'popdLs', 'postErr', 'prntEx', 'rnPrcs', 'rnPrcsOut', 'sp', 's2b', 'setTmplt', 'sndDLst', 'strTm2ms', 'strTm2s', 'tm2str', 'tm2str2', 'dt_tm', 'dt_tm2', 'dtm', 'now2DT', 'tst', 'usrId', 'valInDct', 'path_add', 'path_appnd', 'get_jwt', 'sort_gbls', 'indnt', 'dednt', 'indent', 'remov', 'b64enc', 'b64dcd', 'fn1', 'millis', 'gtsrc', 'gtsig', 'gtprms', 'gtmbs', 'sg', 'dct', 'msk', 'i20', 'i24', 'iv', 'fnd', 'hi', 'hr', 'bi', 'br']
#breakpoint()
