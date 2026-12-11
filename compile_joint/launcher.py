"""Run jobs.txt with NPROC slots; slot k is pinned to logical CPU k (taskset), nice 10.
usage: nohup python3 launcher.py NPROC [JOBFILE] [CPU_OFFSET] > sweep.log 2>&1 &
Skips jobs whose result JSON already exists (restartable)."""
import os, subprocess, sys, time
NP = int(sys.argv[1]) if len(sys.argv) > 1 else 16
JOBFILE = sys.argv[2] if len(sys.argv) > 2 else "jobs.txt"
OFF = int(sys.argv[3]) if len(sys.argv) > 3 else 0
env = dict(os.environ, XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1",
           OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
os.makedirs("logs", exist_ok=True)
jobs = [l.split() for l in open(JOBFILE) if l.strip()]

def tag(a):
    if "--g2" in a:
        return f"{a[0]}_g{a[a.index('--g2')+1]}_L{a[1]}"
    t, L, g = a[0], a[1], a[2]
    k = a[a.index("--k_wall") + 1]; w = a[a.index("--lam_wall") + 1]; s = a[a.index("--seed") + 1]
    return f"{t}_g{g}_k{k}_w{float(w):g}_L{L}_s{s}"

SCRIPT = "polish.py" if "polish" in JOBFILE else "run_one.py"
RDIR = "results_polish" if "polish" in JOBFILE else "results"
jobs = [a for a in jobs if not os.path.exists(f"{RDIR}/{tag(a)}.json")]
print(f"{len(jobs)} jobs to run on {NP} slots", flush=True)
running = {}   # slot -> (Popen, tag)
t0 = time.time(); done = 0
while jobs or running:
    for slot in range(NP):
        if slot in running and running[slot][0].poll() is not None:
            p, tg = running.pop(slot); done += 1
            line = [l for l in open(f"logs/{tg}.log") if l.startswith("DONE")]
            print(f"[{time.time()-t0:7.0f}s] {done} rc={p.returncode} " + (line[0].strip() if line else tg + " FAILED"), flush=True)
        if slot not in running and jobs:
            a = jobs.pop(0); tg = tag(a)
            cmd = ["taskset", "-c", str(slot + OFF), "nice", "-n", "10", "./venv/bin/python", SCRIPT] + a
            running[slot] = (subprocess.Popen(cmd, stdout=open(f"logs/{tg}.log", "w"),
                                              stderr=subprocess.STDOUT, env=env), tg)
    time.sleep(2)
print("SWEEP_FINISHED", flush=True)
