"""Run jobs2.txt (sorted by depth) on CPUs 28-31, one single-threaded job per CPU, nice 10."""
import os, subprocess, time, threading, queue
CPUS = [28, 29, 30, 31]
env = dict(os.environ, JAX_ENABLE_X64="1", XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1",
           OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
root = os.path.dirname(os.path.abspath(__file__))
q = queue.Queue()
for line in open(os.path.join(root, "jobs2.txt")):
    if line.strip(): q.put(line.split()[1])
WAIT = {30: 561462, 29: 561463, 31: 563611}
def worker(cpu):
    while WAIT.get(cpu) and os.path.exists(f"/proc/{WAIT[cpu]}"):
        time.sleep(20)
    while True:
        try: d = q.get_nowait()
        except queue.Empty: return
        wd = os.path.join(root, d)
        if os.path.exists(os.path.join(wd, "DONE")): continue
        t0 = time.time()
        with open(os.path.join(wd, "run.log"), "w") as log:
            rc = subprocess.call(["taskset", "-c", str(cpu), "nice", "-n", "10", os.path.join(root, "venv/bin/python"), "run_su27.py"],
                                 cwd=wd, env=env, stdout=log, stderr=subprocess.STDOUT)
        with open(os.path.join(wd, "DONE" if rc == 0 else "FAILED"), "w") as f:
            f.write(f"rc={rc} wall_s={time.time()-t0:.1f} cpu={cpu}\n")
        print(d, rc, f"{time.time()-t0:.0f}s", flush=True)
ts = [threading.Thread(target=worker, args=(c,)) for c in CPUS]
[t.start() for t in ts]; [t.join() for t in ts]
print("ALL DONE", flush=True)
