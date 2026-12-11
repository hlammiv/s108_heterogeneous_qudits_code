from grp import *
from collections import Counter
from fractions import Fraction
els = tables('ht')
re = [Fraction(round(2*np.trace(g).real), 2) for g in els]
cnt = Counter(re)
print("ReTr class sizes:", sorted(cnt.items(), key=lambda x: -x[1]))
Hp = [Fraction(3), Fraction(-3,2), Fraction(-1), Fraction(-1,2), Fraction(0), Fraction(1), Fraction(1,2)]
sizesH = [cnt[x] for x in Hp]
print("H' order (3,-3/2,-1,-1/2,0,1,1/2) sizes:", sizesH)
Hp2 = [Fraction(3), Fraction(-3,2), Fraction(0), Fraction(-1), Fraction(1,2), Fraction(1), Fraction(-1,2)]
print("planned order (3,-3/2,0,-1,1/2,1,-1/2) sizes:", [cnt[x] for x in Hp2])
tab = [1,2,24,9,18,18,36]
print("Table II sizes:", tab)
def shifts(sizes, start=6, both=False):
    tot = 0
    for c, n in enumerate(sizes):
        k = (c-start) % 7
        tot += n*(min(k, 7-k) if both else k)
    return tot
for name, s in (("TableII", tab), ("H'", sizesH)):
    print(name, "X7 single shifts from |6>:", shifts(s), " #controlled ops:", 108 - s[6],
          " with X7^dag allowed:", shifts(s, both=True))
for st in range(7):
    print("H' order, start level", st, "(size", sizesH[st], "): #ctrl ops", 108-sizesH[st], " shifts", shifts(sizesH, st))
