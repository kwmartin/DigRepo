import shutil, glob
src = '/home/martin/.xschem/std28_lib/diglib28/sym_bak_2026-07-24/'
dst = '/home/martin/.xschem/std28_lib/diglib28/sym/'
count = 0
for f in glob.glob(src + '*.sym'):
    shutil.copy2(f, dst)
    count += 1
print(f'Restored {count} files from backup')
