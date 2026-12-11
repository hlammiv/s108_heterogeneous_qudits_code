"""Stage library: Denis's stored targets and my own reconstruction of the 2408.00075 stages,
all as operators on the register |a>_27 |b>_4, index 4a+b, a=9p+3q+r, b=2s+t (s = V^2 qubit, t = V qubit)."""
import numpy as np, itertools, json
from group import w, F3
B = "/home/hlamm/Desktop/QC/discrete_gates/s108_qudits/denis_data/Data and codes/"
PATHS = {'Z3':'Calcolo_FFT_27/FFT_Z3/10','T27':'Calcolo_FFT_27/Twiddle Delta27/10','DFT27':'Calcolo_FFT_27/dft delta 27/20',
 'T54':'Calcolo_FFT_54/twiddle_54_ft/10','PHI54':'Calcolo_FFT_54/FFT_54_phase/10','DFT54':'Calcolo_FFT_54/dft (on ququart: Hadamard)/1',
 'U':'Calcolo_FFT_108/twiddle_108_u_gate/10','V':'Calcolo_FFT_108/twiddle_108_v_gate/10','Vb':'Calcolo_FFT_108/twiddle_108_v_inverse_gate/10',
 'DFT108':'Calcolo_FFT_108/dft ququart gate hadamard/1'}
import functools
@functools.lru_cache(None)
def _denis(k):
    d = json.load(open(B+PATHS[k]+'/target_su27.json'))
    return np.array(d['real']) + 1j*np.array(d['imag'])

I3, I4, I27 = np.eye(3), np.eye(4), np.eye(27)
def k3(A, B_, C_): return np.kron(np.kron(A, B_), C_)
def dig(a): return a//9, (a//3) % 3, a % 3
def perm27(f, phase=None):
    """permutation |p,q,r> -> |f(p,q,r)>, optional phase(p,q,r) (applied before)"""
    M = np.zeros((27, 27), complex)
    for a in range(27):
        p, q, r = dig(a); P_, Q_, R_ = f(p, q, r)
        M[9*P_+3*Q_+R_, a] = 1 if phase is None else phase(p, q, r)
    return M
def diag27(fun): return np.diag([fun(*dig(a)) for a in range(27)])
def on_a(M): return np.kron(M, I4)
def on_b(M): return np.kron(I27, M)
def ctrl(M, bset):
    out = np.zeros((108, 108), complex)
    for b in range(4):
        P = np.zeros((4, 4)); P[b, b] = 1
        out += np.kron(M if b in bset else I27, P)
    return out
S_HI = (2, 3)   # s=1
T_LO = (1, 3)   # t=1
H2 = np.array([[1, 1], [1, -1]])/np.sqrt(2)

# ---- my reconstruction of reference stages ----
def ref_stages(tw_sign=1, phi27='ref', v_phase=1.0, lamS='a0', U_variant='circuit', phi54='circuit', chi_sign=1):
    X = np.roll(I3, chi_sign, axis=0)  # chi|x>=|x+chi_sign>
    st = []
    st.append(('Z3', on_a(k3(F3, F3, I3))))
    st.append(('T27', on_a(perm27(lambda p, q, r: (p, (q+tw_sign*p*r) % 3, r)))))
    st.append(('DFT27', on_a(k3(I3, I3, F3))))
    if phi27 == 'ref':   # H3 on C, chi^2 on C controlled (p,r) [power p*r], H3^dag on C
        CX2 = perm27(lambda p, q, r: (p, (q+2*chi_sign*p*r) % 3, r))
        M = k3(I3, F3.conj().T, I3) @ CX2 @ k3(I3, F3, I3)
    elif phi27 is None:
        M = I27
    else:
        M = diag27(lambda p, q, r: w**(phi27*p*q*r))
    st.append(('PHI27', on_a(M)))
    st.append(('T54', ctrl(perm27(lambda p, q, r: (p, (-q) % 3, (-r) % 3 if p == 0 else r)), S_HI)))
    st.append(('DFT54', on_b(np.kron(H2, np.eye(2)))))
    st.append(('PHI54', ctrl(phi54_mat(phi54), S_HI)))
    st.append(('LS', lamS_op(lamS)))
    st.append(('U', ctrl(U_mat(U_variant, X), T_LO)))
    Vm = F3/1j
    st.append(('V', ctrl(block_on_p(1, v_phase*np.kron(Vm, I3)), T_LO)))
    st.append(('Vb', ctrl(block_on_p(2, v_phase*np.kron(Vm.conj(), I3)), T_LO)))
    st.append(('DFT108', on_b(np.kron(np.eye(2), H2))))
    st.append(('PHIS', on_b(np.diag([1, 1, 1, -1]))))
    return st

def block_on_p(p0, blk9):
    M = np.eye(27, dtype=complex); M[9*p0:9*p0+9, 9*p0:9*p0+9] = blk9; return M

def U_mat(variant, X=np.roll(I3, 1, axis=0)):
    Xd = X.T
    if variant == 'circuit':
        # Fig. Us108 of 2408.00075 on (C,E): chi on E; chi^dag on E if C=0; chi^dag on C; chi on C if E=0
        def f(q, r):
            r = (r + 1) % 3 if X[1, 0] else (r - 1) % 3
            if q == 0: r = (r - 1) % 3 if X[1, 0] else (r + 1) % 3
            q = (q - 1) % 3 if X[1, 0] else (q + 1) % 3
            if r == 0: q = (q + 1) % 3 if X[1, 0] else (q - 1) % 3
            return q, r
    elif variant == 'minus_i':   # (q,r)->(r,-q)
        f = lambda q, r: (r, (-q) % 3)
    elif variant == 'plus_i':
        f = lambda q, r: ((-r) % 3, q)
    M = np.eye(27)
    blk = np.zeros((9, 9))
    for q, r in itertools.product(range(3), repeat=2):
        Q, R = f(q, r); blk[3*Q+R, 3*q+r] = 1
    M[:9, :9] = blk
    return M

def phi54_mat(kind):
    if kind == 'circuit':
        # Z2 := diag(1,-1,-1)?  ambiguous; we use 'Z2 = diag(1,1,-1)' alt below. Leave both.
        Z = np.diag([1, -1, -1])
    elif kind == 'circuitB':
        Z = np.diag([1, 1, -1])
    elif kind == 'circuitC':
        Z = np.diag([1, -1, 1])
    M = np.kron(np.kron(Z, I3), I3)
    M = M @ block_on_p(0, np.kron(Z, I3))
    D = np.eye(27); D[0:3, 0:3] = Z
    return D @ M

def lamS_op(kind):
    D = np.ones(108, complex)
    for a in range(27):
        for b in range(4):
            if b == 3 and (kind == 'all' or (kind == 'a0' and a == 0) or (kind == 'a0_or_pnz' and (a == 0 or a >= 9))):
                D[4*a+b] = 1j
    return np.diag(D)

def denis_stages(phi27=2, lamS='a0', ctrlT54=S_HI, ctrlPHI54=S_HI, ctrlUV=T_LO, dag=()):
    def g(k):
        M = denis(k)
        return M.conj().T if k in dag else M
    st = []
    st.append(('Z3', on_a(g('Z3'))))
    st.append(('T27', on_a(g('T27'))))
    st.append(('DFT27', on_a(g('DFT27'))))
    st.append(('PHI27', on_a(I27 if phi27 is None else diag27(lambda p, q, r: w**(phi27*p*q*r)))))
    st.append(('T54', ctrl(g('T54'), ctrlT54)))
    st.append(('DFT54', on_b(g('DFT54'))))
    st.append(('PHI54', ctrl(g('PHI54'), ctrlPHI54)))
    st.append(('LS', lamS_op(lamS)))
    st.append(('U', ctrl(g('U'), ctrlUV)))
    st.append(('V', ctrl(g('V'), ctrlUV)))
    st.append(('Vb', ctrl(g('Vb'), ctrlUV)))
    st.append(('DFT108', on_b(g('DFT108'))))
    st.append(('PHIS', on_b(np.diag([1, 1, 1, -1]))))
    return st

def assemble(st):
    U = np.eye(108, dtype=complex)
    for _, M in st: U = M @ U
    return U
def denis(k): return _denis(k).copy()

def denis_override(name, dag=False):
    """Denis's target for one stage, embedded with the reference control (as 108x108)."""
    if name == 'Vpair':   # Denis's V and Vbar together
        Vd, Vbd = denis('V'), denis('Vb')
        if dag: Vd, Vbd = Vd.conj().T, Vbd.conj().T
        return {'V': ctrl(Vd, T_LO), 'Vb': ctrl(Vbd, T_LO)}
    M = denis(name)
    if dag: M = M.conj().T
    if name in ('Z3', 'T27', 'DFT27'): return {name: on_a(M)}
    if name in ('T54', 'PHI54'): return {name: ctrl(M, S_HI)}
    if name == 'U': return {'U': ctrl(M, T_LO)}
    if name in ('DFT54', 'DFT108'): return {name: on_b(M)}

def apply_overrides(st, ov):
    return [(n, ov.get(n, M)) for n, M in st]
