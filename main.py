import re,glob
f,=glob.glob('/input/*')
open('/output'+f[6:-2]+'out','w').write(str(sum(map(int,re.findall(r'took=(\d+)ms',open(f).read())))))
