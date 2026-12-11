"""Run a job file (one argument line per job: SCRIPT ARGS...) on NPROC single-thread slots, slot k pinned to
CPU k+OFF, nice 10.  Skips jobs whose output JSON or log exists (restartable; several launchers can share a job file,
e.g. one running it reversed).  Delete the log of a failed job to rerun it.  Logs are logs/<outdir>__<name>.log (since round 13).
usage: nohup python3 launcher.py NPROC JOBFILE [OFF] > JOBFILE.log 2>&1 &"""
import os, subprocess, sys, time
NP, JOBFILE = int(sys.argv[1]), sys.argv[2]
OFF = int(sys.argv[3]) if len(sys.argv) > 3 else 0
env = dict(os.environ, XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1",
           OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", JAX_ENABLE_X64="1")
os.makedirs("logs", exist_ok=True)


def out_of(a):
    if a[0] == "run_one.py":
        od = a[a.index("--outdir") + 1] if "--outdir" in a else "results"
        return f"{od}/{a[1]}_L{a[2]}_s{a[3]}.json"
    if a[0] == "grow48.py":
        od = a[a.index("--outdir") + 1] if "--outdir" in a else "results_g48"
        return f"{od}/{a[1]}_L{a[3]}_g{a[2]}s{a[4]}.json"
    if a[0] == "lm_polish.py":
        od = a[a.index("--outdir") + 1] if "--outdir" in a else "results_lm"
        return f"{od}/{a[1]}_L{a[2]}_lm.json"
    if a[0] == "polish48.py":
        od = a[a.index("--outdir") + 1] if "--outdir" in a else "results_p48"
        return f"{od}/{a[1]}_L{a[2]}_" + ("p48" if od == "results_p48" else "p48b") + ".json"
    tag = a[a.index("--tag") + 1] if "--tag" in a else "p"
    return f"results_polish/{a[1]}_L{a[2]}_{tag}.json"


jobs = [l.split() for l in open(JOBFILE) if l.strip()]
jobs = [a for a in jobs if not os.path.exists(out_of(a))]
print(f"{len(jobs)} jobs on {NP} slots", flush=True)
running, t0, done = {}, time.time(), 0
while jobs or running:
    for slot in range(NP):
        if slot in running and running[slot][0].poll() is not None:
            p, lg = running.pop(slot); done += 1
            line = [l for l in open(lg) if l.startswith("DONE")]
            print(f"[{time.time()-t0:7.0f}s] {done} rc={p.returncode} " + (line[0].strip() if line else lg + " FAILED"), flush=True)
        while slot not in running and jobs:
            a = jobs.pop(0); lg = "logs/" + out_of(a).replace("/", "__").replace(".json", ".log")   # outdir in the name (round 13: results_lm2 vs results_lm)
            if os.path.exists(out_of(a)) or os.path.exists(lg):   # done or started by another launcher
                continue
            cmd = ["taskset", "-c", str(slot + OFF), "nice", "-n", os.environ.get("LAUNCH_NICE", "10")] + \
                  (["chrt", "--idle", "0"] if os.environ.get("LAUNCH_IDLE") else []) + \
                  [os.path.expanduser("~/s108_joint_snap/venv/bin/python")] + a   # LAUNCH_NICE / LAUNCH_IDLE=1: low priority
            running[slot] = (subprocess.Popen(cmd, stdout=open(lg, "w"), stderr=subprocess.STDOUT, env=env), lg)
    time.sleep(1)
print("SWEEP_FINISHED", flush=True)
