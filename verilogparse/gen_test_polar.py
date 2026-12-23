import numpy as np

PERIODS        = 1000
PTS_PER_PERIOD = 1000
AMPLITUDE      = 0.6
FREQUENCY      = 100e6          # 100 MHz
SAMPLE_STEP    = 1 / (FREQUENCY * PTS_PER_PERIOD)   # 1 ps

n = PERIODS * PTS_PER_PERIOD                         # 1,000,000 points
t = np.arange(n) * SAMPLE_STEP
y = AMPLITUDE * np.sin(2 * np.pi * FREQUENCY * t)

output_file = "smpl_100MHz.dat"
np.savetxt(output_file, y, fmt="%.9f")
print(f"Wrote {n} values to {output_file}  (dt = {SAMPLE_STEP*1e12:.3f} ps)")
