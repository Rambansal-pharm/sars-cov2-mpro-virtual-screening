"""Per-residue contact analysis of the top docked pose for each ligand.

Discovery Studio shows this visually; this computes it so it can be tabulated
and compared across the set. For each ligand's best-scoring pose, every
receptor residue with a heavy atom within CONTACT_CUTOFF of a ligand heavy
atom is recorded as a contact.

Contacts are classified crudely and deliberately so:

  polar       - N/O to N/O within H_BOND_CUTOFF. This is a distance criterion
                only. Real hydrogen bond assignment needs hydrogen positions
                and donor-H-acceptor angles, neither of which is used here, so
                these are "possible hydrogen bonds", not hydrogen bonds.
  hydrophobic - C to C within CONTACT_CUTOFF.

The question the analysis is built to answer: do the top-scoring compounds
contact the catalytic dyad (His41, Cys145)? A compound that scores well while
binding somewhere other than the active site is not a hit.
"""
import json, csv
from pathlib import Path
from collections import defaultdict
import math

ROOT = Path(__file__).resolve().parent.parent
CONTACT_CUTOFF = 4.0   # angstroms, heavy atom to heavy atom
H_BOND_CUTOFF  = 3.5   # angstroms, N/O to N/O
CATALYTIC = {"HIS41", "CYS145"}


def read_receptor(path):
    atoms = []
    for l in path.read_text().splitlines():
        if not l.startswith(("ATOM", "HETATM")):
            continue
        el = l[12:16].strip()
        if el.startswith("H"):
            continue
        atoms.append((
            l[17:20].strip() + l[22:26].strip(),          # residue label
            el[0],                                        # element, roughly
            float(l[30:38]), float(l[38:46]), float(l[46:54])
        ))
    return atoms


def read_best_pose(path):
    """First MODEL only: Vina writes poses best-first."""
    atoms, started = [], False
    for l in path.read_text().splitlines():
        if l.startswith("MODEL"):
            if started:
                break
            started = True
            continue
        if l.startswith("ENDMDL"):
            break
        if l.startswith(("ATOM", "HETATM")):
            el = l[77:79].strip() or l[12:16].strip()[0]
            if el in ("H", "HD"):
                continue
            atoms.append((el[0], float(l[30:38]), float(l[38:46]), float(l[46:54])))
    return atoms


def contacts(rec, lig):
    found = defaultdict(lambda: {"polar": 0, "hydrophobic": 0, "min_dist": 99.0})
    for res, rel, rx, ry, rz in rec:
        for lel, lx, ly, lz in lig:
            d = math.dist((rx, ry, rz), (lx, ly, lz))
            if d > CONTACT_CUTOFF:
                continue
            e = found[res]
            e["min_dist"] = min(e["min_dist"], d)
            if rel in "NO" and lel in "NO" and d <= H_BOND_CUTOFF:
                e["polar"] += 1
            elif rel == "C" and lel == "C":
                e["hydrophobic"] += 1
    return found


def main():
    rec = read_receptor(ROOT / "results/docking/receptor.pdbqt")
    print(f"receptor heavy atoms: {len(rec)}")

    results = {r["cid"]: r for r in
               json.loads((ROOT / "results/docking/docking_results.json").read_text())}
    names = {r["cid"]: r["name"] for r in
             csv.DictReader(open(ROOT / "data/processed/screening_summary.csv"))}

    rows, residue_tally = [], defaultdict(int)
    for pose_file in sorted((ROOT / "results/docking").glob("poses_*.pdbqt")):
        cid = pose_file.stem.replace("poses_", "")
        if cid == "N3_redock":
            continue
        lig = read_best_pose(pose_file)
        if not lig:
            print(f"  {cid}: no pose atoms read, skipping")
            continue
        cs = contacts(rec, lig)
        dyad = sorted(r for r in cs if r in CATALYTIC)
        for r in cs:
            residue_tally[r] += 1
        rows.append(dict(
            cid=cid,
            name=names.get(cid, cid),
            affinity=results.get(cid, {}).get("affinity"),
            n_contacts=len(cs),
            polar=sum(v["polar"] for v in cs.values()),
            hydrophobic=sum(v["hydrophobic"] for v in cs.values()),
            his41="yes" if "HIS41" in cs else "no",
            cys145="yes" if "CYS145" in cs else "no",
            dyad_contact=";".join(dyad) or "none",
            # ALL contacted residues, nearest first. Not truncated: the contact
            # map is built from this column, and a truncated list would render
            # as a missing contact rather than a distant one.
            residues=";".join(sorted(cs, key=lambda r: cs[r]["min_dist"])),
        ))

    rows.sort(key=lambda r: (r["affinity"] is None, r["affinity"] or 0))
    out = ROOT / "results/interactions.csv"
    with open(out, "w", newline="") as f:
        wtr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wtr.writeheader(); wtr.writerows(rows)

    print(f"\n{'Compound':<20}{'Aff':>7}{'Contacts':>10}{'Polar':>7}{'His41':>7}{'Cys145':>8}")
    print("-" * 60)
    for r in rows:
        print(f"{r['name']:<20}{r['affinity']:>7.2f}{r['n_contacts']:>10}"
              f"{r['polar']:>7}{r['his41']:>7}{r['cys145']:>8}")

    both = [r for r in rows if r["his41"] == "yes" and r["cys145"] == "yes"]
    either = [r for r in rows if r["his41"] == "yes" or r["cys145"] == "yes"]
    print(f"\ncontacting both catalytic residues: {len(both)}/{len(rows)}")
    print(f"contacting at least one:            {len(either)}/{len(rows)}")

    print("\nmost frequently contacted residues:")
    for res, n in sorted(residue_tally.items(), key=lambda kv: -kv[1])[:12]:
        print(f"  {res:<10} {n}/{len(rows)} compounds")
    print(f"\nwritten to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
