import os, numpy as np
from pathlib import Path
from openbabel import pybel
from vina import Vina
w = Path(os.environ["HOME"])/"dockwork"
src = Path(os.environ["HOME"])/"mnt/Documents/mpro-virtual-screening"
pdb = (src/"data/receptor/6LU7.pdb").read_text().splitlines()
lig = [l for l in pdb if l.startswith(("ATOM","HETATM")) and l[21]=="C"]
(w/"n3_crystal.pdb").write_text("\n".join(lig)+"\nEND\n")
xtal = np.array([[float(l[30:38]),float(l[38:46]),float(l[46:54])] for l in lig if l[76:78].strip()!="H"])
print(f"N3 crystal heavy atoms: {len(xtal)}", flush=True)
m = next(pybel.readfile("pdb", str(w/"n3_crystal.pdb")))
o = pybel.Outputfile("pdbqt", str(w/"n3.pdbqt"), overwrite=True); o.write(m); o.close()
print("n3.pdbqt written", flush=True)
cx, cy, cz, size = [float(x) for x in (w/"box.txt").read_text().split()]
v = Vina(sf_name="vina", cpu=2, seed=42, verbosity=0)
v.set_receptor(str(w/"receptor.pdbqt"))
v.set_ligand_from_file(str(w/"n3.pdbqt"))
v.compute_vina_maps(center=[cx,cy,cz], box_size=[size,size,size])
v.dock(exhaustiveness=2, n_poses=3)
e = v.energies(n_poses=5)
v.write_poses(str(w/"poses_N3_redock.pdbqt"), n_poses=5, overwrite=True)
print(f"best affinity {e[0][0]:.2f}", flush=True)
blocks=[b for b in (w/"poses_N3_redock.pdbqt").read_text().split("MODEL") if b.strip()]
best=None
for i,blk in enumerate(blocks):
    xyz=np.array([[float(l[30:38]),float(l[38:46]),float(l[46:54])] for l in blk.splitlines()
                  if l.startswith(("ATOM","HETATM")) and l[77:79].strip() not in ("H","HD")])
    n=min(len(xyz),len(xtal)); r=float(np.sqrt(((xyz[:n]-xtal[:n])**2).sum(axis=1).mean()))
    print(f"  pose {i+1}: {e[i][0]:>7.2f} kcal/mol  RMSD {r:>5.2f} A ({len(xyz)} vs {len(xtal)} atoms)", flush=True)
    best = r if best is None or r<best else best
print(f"best RMSD {best:.2f} A", flush=True)
(w/"validation.txt").write_text(f"best_rmsd {best:.3f}\nbest_affinity {e[0][0]:.3f}\nn_xtal_atoms {len(xtal)}\n")
