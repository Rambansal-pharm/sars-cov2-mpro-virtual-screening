# Resumable docking: each invocation docks whatever is not yet done, until its
# time budget runs out. Results accumulate in docking_results.json.
from vina import Vina
from pathlib import Path
import os, glob, json, time, sys

w = Path(os.environ["HOME"])/"dockwork"
cx, cy, cz, size = [float(x) for x in (w/"box.txt").read_text().split()]
res_file = w/"docking_results.json"
done = {}
if res_file.exists():
    try: done = {r["cid"]: r for r in json.loads(res_file.read_text())}
    except Exception: done = {}

budget = float(sys.argv[1]) if len(sys.argv) > 1 else 150
start = time.time()
files = sorted(glob.glob(str(w/"ligands/*.pdbqt")))
todo = [f for f in files if Path(f).stem not in done]
print(f"{len(done)} done, {len(todo)} remaining, budget {budget:.0f}s", flush=True)

for f in todo:
    if time.time() - start > budget:
        print("budget reached; rerun to continue", flush=True); break
    cid = Path(f).stem; t0 = time.time()
    try:
        v = Vina(sf_name="vina", cpu=2, seed=42, verbosity=0)
        v.set_receptor(str(w/"receptor.pdbqt"))
        v.set_ligand_from_file(f)
        v.compute_vina_maps(center=[cx,cy,cz], box_size=[size,size,size])
        v.dock(exhaustiveness=8, n_poses=9)
        e = v.energies(n_poses=9)
        v.write_poses(str(w/f"poses_{cid}.pdbqt"), n_poses=3, overwrite=True)
        done[cid] = {"cid": cid, "affinity": round(float(e[0][0]),3),
                     "modes": [round(float(r[0]),3) for r in e],
                     "seconds": round(time.time()-t0,1)}
        print(f"  CID {cid:<12} {done[cid]['affinity']:>7.2f} kcal/mol  ({done[cid]['seconds']:.0f}s)", flush=True)
    except Exception as ex:
        done[cid] = {"cid": cid, "affinity": None, "error": f"{type(ex).__name__}: {ex}"}
        print(f"  CID {cid:<12} FAILED {type(ex).__name__}", flush=True)
    res_file.write_text(json.dumps(list(done.values()), indent=2))

n_ok = sum(1 for r in done.values() if r.get("affinity") is not None)
print(f"total complete: {n_ok}/{len(files)}", flush=True)
