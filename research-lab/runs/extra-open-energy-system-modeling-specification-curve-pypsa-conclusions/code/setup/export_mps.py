"""Write the composed 40-node network's LP to MPS for solver timing (no solution is read)."""
import sys, time
import pypsa
t0 = time.time()
n = pypsa.Network(sys.argv[1])
m = n.optimize.create_model()
m.to_file(sys.argv[2], io_api="mps")
print("exported", sys.argv[2], round(time.time() - t0), "s")
