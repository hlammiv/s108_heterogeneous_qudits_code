"""Run jobs.txt (lines: TARGET L SEED) with one single-threaded job per listed CPU (taskset, nice 10). Restartable.
usage: nohup python3 launcher.py CPU_LIST [JOBFILE] > launcher.log 2>&1 &"""
import os, subprocess, sys, time, threading, queue
HERE = os.path.dirname(os.path.abspath(__file__))
CPUS = [int(c) for c in sys.argv[1].split(",")]
JOBFILE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "jobs.txt")
PY = os.environ.get("PYBIN", os.path.join(HERE, "venv/bin/python"))
env = dict(os.environ, JAX_ENABLE_X64="1", XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1",
           OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
os.makedirs(os.path.join(HERE, "logs"), exist_ok=True)
q = queue.Queue()
for line in open(JOBFILE):
    if line.strip(): q.put(tuple(line.split()))
T0 = time.time()
def worker(cpu):
    while True:
        try: name, L, s = q.get_nowait()
        except queue.Empty: return
        if os.path.exists(os.path.join(HERE, "circuits", f"{name}_L{L}_s{s}.json")): continue
        t0 = time.time()
        with open(os.path.join(HERE, "logs", f"{name}_L{L}_s{s}.log"), "w") as log:
            rc = subprocess.call(["taskset", "-c", str(cpu), "nice", "-n", "10", PY, "-I", os.path.join(HERE, "run_one.py"), name, L, s],
                                 cwd=HERE, env=env, stdout=log, stderr=subprocess.STDOUT)
        print(f"[{time.time()-T0:7.0f}s] {name} L={L} s={s} rc={rc} wall={time.time()-t0:.0f}s cpu={cpu}", flush=True)
ts = [threading.Thread(target=worker, args=(c,)) for c in CPUS]
[t.start() for t in ts]; [t.join() for t in ts]
print(f"ALL DONE {time.time()-T0:.0f}s", flush=True)
