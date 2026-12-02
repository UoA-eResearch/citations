"""Solver timing probe for the specification-curve lead: PDLP (HiGHS cuPDLP-C, CPU) on the composed 40-node network.
Only solve time and termination status are recorded; no capacities or costs are read."""
import json, sys, time
import pypsa
n = pypsa.Network(sys.argv[1])
t0 = time.time()
status, cond = n.optimize(solver_name="highs", solver_options={
    "solver": "pdlp", "time_limit": float(sys.argv[2]), "threads": 16, "parallel": "on",
    "primal_feasibility_tolerance": 1e-5, "dual_feasibility_tolerance": 1e-5, "pdlp_d_gap_tol": 1e-4})
json.dump({"status": status, "condition": cond, "seconds": round(time.time() - t0)}, open(sys.argv[3], "w"))
print("probe done", status, cond, round(time.time() - t0), "s")
