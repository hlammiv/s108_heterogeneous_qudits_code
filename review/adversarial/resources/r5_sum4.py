"""R5: ququart pieces vs Z4 addition. Run: python3 -I r5_sum4.py <files...>"""
import json, sys, numpy as np, itertools
for f in sys.argv[1:]:
    d = json.load(open(f)); M = np.array(d['real']) + 1j*np.array(d['imag'])
    print(f.split('Calcolo Multiplication gate/')[1], "perm:", [int(np.argmax(abs(M[:, j]))) for j in range(4)])
X4 = [1,2,3,0]; print("X_4 (+1 mod 4):", X4, " X_4^2:", [2,3,0,1])
# best you can do with ba_dc controlled on b0 and cd_ab controlled on b1:
bad = [(b, bp) for b, bp in itertools.product(range(4), repeat=2) if (b ^ bp) != (b + bp) % 4]
print("XOR(b,b') != b+b' mod 4 on", len(bad), "of 16 pairs, e.g.", bad[:4])
# group check: V^b V^b' = V^(b+b' mod 4), not V^(b xor b')
