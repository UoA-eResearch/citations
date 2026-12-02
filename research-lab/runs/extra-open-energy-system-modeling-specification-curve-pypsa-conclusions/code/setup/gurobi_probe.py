"""Gurobi barrier timing on the 40-node LP (MPS). Records time and status only."""
import json, sys, time
import gurobipy as gp
m = gp.read(sys.argv[1])
for k, v in {"Method": 2, "Crossover": 0, "Threads": int(sys.argv[2]), "TimeLimit": 3600, "BarConvTol": 1e-5,
             "FeasibilityTol": 1e-5, "OptimalityTol": 1e-5, "Seed": 123, "LogFile": sys.argv[3] + ".log"}.items():
    m.setParam(k, v)
t0 = time.time(); m.optimize()
json.dump({"status": m.Status, "seconds": round(time.time() - t0), "threads": int(sys.argv[2]), "barrier_iterations": m.BarIterCount},
          open(sys.argv[3], "w"))
print("gurobi done", m.Status, round(time.time() - t0), "s")
