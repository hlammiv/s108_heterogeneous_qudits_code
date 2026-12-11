"""For many input labelings (E convention, b<->V-power map, digit order, trit signs, product order) scan a grid of
'corrected' chains and single substitutions of Denis's targets. Output: which substitutions can EVER pass the
isotypic test (every output basis state inside one irrep's isotypic component)."""
import numpy as np, itertools, collections, sys, json
from group import *
from stages import *
from fftcheck import *
chunk, nchunks = int(sys.argv[1]), int(sys.argv[2])
labs = list(itertools.product(['dn', 'up'], ['pqrs', 'spqr'], ['s', '-s', 'swap'],
                              list(itertools.permutations(range(3))), list(itertools.product([1, -1], repeat=3))))
labs = labs[chunk::nchunks]
subs = [None, ('Z3', False), ('T27', False), ('T27', True), ('DFT27', False), ('DFT27', True), ('T54', False), ('PHI54', False),
        ('U', False), ('U', True), ('Vpair', False), ('Vpair', True), ('DFT54', False), ('DFT108', False)]
grid = list(itertools.product([1, 1j, -1, -1j], ['a0', 'all', 'a0_or_pnz'], ['circuit', 'minus_i', 'plus_i'], ['ref', 1, 2], [1, -1]))
OV = {s: denis_override(*s) for s in subs if s}
out = []
Gs = {}
for En, order, bm, dp, sg in labs:
    if (En, order) not in Gs: Gs[(En, order)] = Group(E=E_dn if En == 'dn' else E_up, order=order)
    G = Gs[(En, order)]
    ch = Checker(G, labeling(G, dp, sg, bm))
    for vph, lamS, Uv, phi27, tw in grid:
        st = ref_stages(tw, phi27, vph, lamS, Uv, 'circuit', 1)
        for s in subs:
            stt = apply_overrides(st, OV[s]) if s else st
            U = assemble(stt)
            for nm, UU in (('U', U), ('Udag', U.conj().T)):
                if ch.iso_fast(UU) < 1e-8:
                    out.append(dict(lab=[En, order, bm, list(dp), list(sg)], vph=str(vph), lamS=lamS, U=Uv, phi27=str(phi27), tw=tw,
                                    sub=str(s), which=nm))
json.dump(out, open(f'labscan/labscan_{chunk}.json', 'w'))
print('chunk', chunk, 'labelings', len(labs), 'passes', len(out))
