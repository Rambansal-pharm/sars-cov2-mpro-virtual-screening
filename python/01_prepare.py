"""Prepare receptor and ligands for docking.

Receptor: 6LU7 chain A protein atoms only. Waters, the co-crystallised N3
inhibitor (chain C) and other heteroatoms are removed. Polar hydrogens are
added at pH 7.4 and the result written as a rigid PDBQT.

Binding site: the centre of the co-crystallised N3 inhibitor, validated by
checking that the catalytic dyad (His41, Cys145) falls inside the grid box.

Ligands: PubChem 3D SDF converted to PDBQT with hydrogens added at pH 7.4.
"""
import os, glob
from pathlib import Path
from openbabel import pybel

src = Path(__file__).resolve().parent.parent
w   = Path(os.environ["HOME"]) / "dockwork"
(w / "ligands").mkdir(parents=True, exist_ok=True)

pdb = (src / "data/receptor/6LU7.pdb").read_text().splitlines()

keep = [l for l in pdb if l.startswith("ATOM") and l[21] == "A"]
(w / "receptor_clean.pdb").write_text("\n".join(keep) + "\nEND\n")
print("receptor: chain A protein atoms =", len(keep))

c = [l for l in pdb if l.startswith("HETATM") and l[21] == "C"]
xs = [float(l[30:38]) for l in c]
ys = [float(l[38:46]) for l in c]
zs = [float(l[46:54]) for l in c]
cx, cy, cz = sum(xs)/len(xs), sum(ys)/len(ys), sum(zs)/len(zs)
size = 26.0
print(f"pocket centre ({cx:.2f}, {cy:.2f}, {cz:.2f}), {size} A cube")

for l in pdb:
    if (l.startswith("ATOM") and l[21] == "A"
            and l[22:26].strip() in ("41", "145")
            and l[12:16].strip() in ("NE2", "SG")):
        x, y, z = float(l[30:38]), float(l[38:46]), float(l[46:54])
        d = ((x-cx)**2 + (y-cy)**2 + (z-cz)**2) ** 0.5
        inside = all(abs(a-b) <= size/2 for a, b in ((x,cx),(y,cy),(z,cz)))
        print(f"  {l[17:20]}{l[22:26].strip()}: {d:.1f} A from centre, "
              f"{'inside' if inside else 'OUTSIDE'} the box")
(w / "box.txt").write_text(f"{cx:.3f} {cy:.3f} {cz:.3f} {size}\n")

rec = next(pybel.readfile("pdb", str(w / "receptor_clean.pdb")))
rec.OBMol.AddPolarHydrogens()
out = pybel.Outputfile("pdbqt", str(w / "receptor.pdbqt"), overwrite=True)
out.write(rec); out.close()
txt = [l for l in (w / "receptor.pdbqt").read_text().splitlines()
       if l.startswith(("ATOM", "HETATM"))]
(w / "receptor.pdbqt").write_text("\n".join(txt) + "\n")
print("receptor.pdbqt atoms:", len(txt))

n = 0
for f in sorted(glob.glob(str(src / "data/ligands/*.sdf"))):
    cid = Path(f).stem.replace("CID_", "")
    m = next(pybel.readfile("sdf", f))
    m.OBMol.AddHydrogens(False, True, 7.4)
    o = pybel.Outputfile("pdbqt", str(w / f"ligands/{cid}.pdbqt"), overwrite=True)
    o.write(m); o.close()
    n += 1
print("ligands converted:", n)
