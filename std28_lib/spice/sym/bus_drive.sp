* 24-bit bus driver
* BS23 is MSB, BS0 is LSB

.subckt bus_drive
+ BS33 BS32 BS31 BS30 BS29 BS28 BS27 BS26 BS25 BS24
+ BS23 BS22 BS21 BS20 BS19 BS18 BS17 BS16 BS15 BS14 BS13 BS12
+ BS11 BS10 BS9 BS8 BS7 BS6 BS5 BS4 BS3 BS2 BS1 BS0 VDD VSS
+ CODE=0x100000

* Decode bits from CODE (integer or hex)
.param B33 = (floor(CODE/2**33)) % 2
.param B32 = (floor(CODE/2**32)) % 2
.param B31 = (floor(CODE/2**31)) % 2
.param B30 = (floor(CODE/2**30)) % 2
.param B29 = (floor(CODE/2**29)) % 2
.param B28 = (floor(CODE/2**28)) % 2
.param B27 = (floor(CODE/2**27)) % 2
.param B26 = (floor(CODE/2**26)) % 2
.param B25 = (floor(CODE/2**25)) % 2
.param B24 = (floor(CODE/2**24)) % 2
.param B23 = (floor(CODE/2**23)) % 2
.param B22 = (floor(CODE/2**22)) % 2
.param B21 = (floor(CODE/2**21)) % 2
.param B20 = (floor(CODE/2**20)) % 2
.param B19 = (floor(CODE/2**19)) % 2
.param B18 = (floor(CODE/2**18)) % 2
.param B17 = (floor(CODE/2**17)) % 2
.param B16 = (floor(CODE/2**16)) % 2
.param B15 = (floor(CODE/2**15)) % 2
.param B14 = (floor(CODE/2**14)) % 2
.param B13 = (floor(CODE/2**13)) % 2
.param B12 = (floor(CODE/2**12)) % 2
.param B11 = (floor(CODE/2**11)) % 2
.param B10 = (floor(CODE/2**10)) % 2
.param B9  = (floor(CODE/2**9 )) % 2
.param B8  = (floor(CODE/2**8 )) % 2
.param B7  = (floor(CODE/2**7 )) % 2
.param B6  = (floor(CODE/2**6 )) % 2
.param B5  = (floor(CODE/2**5 )) % 2
.param B4  = (floor(CODE/2**4 )) % 2
.param B3  = (floor(CODE/2**3 )) % 2
.param B2  = (floor(CODE/2**2 )) % 2
.param B1  = (floor(CODE/2**1 )) % 2
.param B0  = (floor(CODE/2**0 )) % 2

  * Drive each bus bit to 0 or VDD
  E33 BS33 VSS VDD VSS {B33}
  E32 BS32 VSS VDD VSS {B32}
  E31 BS31 VSS VDD VSS {B31}
  E30 BS30 VSS VDD VSS {B30}
  E29 BS29 VSS VDD VSS {B29}
  E28 BS28 VSS VDD VSS {B28}
  E27 BS27 VSS VDD VSS {B27}
  E26 BS26 VSS VDD VSS {B26}
  E25 BS25 VSS VDD VSS {B25}
  E24 BS24 VSS VDD VSS {B24}
  E23 BS23 VSS VDD VSS {B23}
  E22 BS22 VSS VDD VSS {B22}
  E21 BS21 VSS VDD VSS {B21}
  E20 BS20 VSS VDD VSS {B20}
  E19 BS19 VSS VDD VSS {B19}
  E18 BS18 VSS VDD VSS {B18}
  E17 BS17 VSS VDD VSS {B17}
  E16 BS16 VSS VDD VSS {B16}
  E15 BS15 VSS VDD VSS {B15}
  E14 BS14 VSS VDD VSS {B14}
  E13 BS13 VSS VDD VSS {B13}
  E12 BS12 VSS VDD VSS {B12}
  E11 BS11 VSS VDD VSS {B11}
  E10 BS10 VSS VDD VSS {B10}
  E9  BS9  VSS VDD VSS {B9}
  E8  BS8  VSS VDD VSS {B8}
  E7  BS7  VSS VDD VSS {B7}
  E6  BS6  VSS VDD VSS {B6}
  E5  BS5  VSS VDD VSS {B5}
  E4  BS4  VSS VDD VSS {B4}
  E3  BS3  VSS VDD VSS {B3}
  E2  BS2  VSS VDD VSS {B2}
  E1  BS1  VSS VDD VSS {B1}
  E0  BS0  VSS VDD VSS {B0}

.ends bus_drive