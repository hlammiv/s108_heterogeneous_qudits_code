import sys, time
import numpy as np
from targets import controlled_uconj
from joint_snap_compiler import JointSnapVariationalCompiler
B = int(sys.argv[1]); it = int(sys.argv[2])
c = JointSnapVariationalCompiler(n_guard=10, k_wall=4, n_layers=30, adam_iters=it, batch=B, verbose=False)
c._build(controlled_uconj())
P0 = c._init_batch(np.random.default_rng(0), B)
t = time.time(); c._adam_batch(P0)[1].block_until_ready(); t1 = time.time() - t
P0 = c._init_batch(np.random.default_rng(1), B)
t = time.time(); c._adam_batch(P0)[1].block_until_ready(); t2 = time.time() - t
print(f"B={B} it={it}: first {t1:.1f}s, second {t2:.1f}s -> {B*it/t2:.0f} restart-iters/s")
