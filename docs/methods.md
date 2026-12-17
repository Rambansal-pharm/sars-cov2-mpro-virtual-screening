# Methods

Exact parameters for the run of 16 December 2026.

## Software

| Tool | Version | Role |
| --- | --- | --- |
| R | 4.5.1 | Structure and property retrieval |
| AutoDock Vina (Python bindings) | 1.2.7 | Docking and scoring |
| Open Babel | 3.1.0 | PDB/SDF to PDBQT conversion, protonation |
| RDKit | 2026.09.2 | Installed as a meeko dependency; not used directly |
| Python | 3.10.12 | Preparation, docking driver, figures |

## Receptor preparation

- Structure 6LU7 downloaded from `files.rcsb.org` on 16 December 2026
- Chain A protein `ATOM` records retained: 2,367 atoms
- Removed: 84 water molecules, the N3 inhibitor (chain C), 21 other heteroatoms
- Polar hydrogens added with Open Babel `AddPolarHydrogens()`
- Written as rigid PDBQT, `ROOT`/`BRANCH` records stripped: 2,891 atoms
- Output: `results/docking/receptor.pdbqt`

## Grid box

Centred on the centroid of the co-crystallised N3 inhibitor (chain C `HETATM`
records, 29 atoms).

| Parameter | Value |
| --- | --- |
| Centre x, y, z | −10.000, 13.090, 67.800 |
| Size x, y, z | 26 × 26 × 26 Å |
| Exhaustiveness | 8 (2 for the N3 redock) |
| Poses per ligand | 9 |
| Seed | 42 |
| CPUs | 2 |

**Box validation.** His41 NE2 lies 7.0 Å from the centre and Cys145 SG 6.2 Å;
both inside the 26 Å cube. A box that excluded the catalytic dyad would be
searching the wrong region.

## Ligand preparation

- 18 compounds resolved by name through PubChem PUG-REST
- Descriptors taken directly from PubChem: molecular weight, XLogP, hydrogen
  bond donors and acceptors, TPSA, rotatable bonds, heavy atom count
- 3D conformers requested with `record_type=3d`; 14 of 18 available
- Hydrogens added at pH 7.4 with Open Babel, converted to PDBQT
- No energy minimisation beyond the PubChem conformer

## Lipinski filtering

Violations counted against MW > 500, XLogP > 5, HBD > 5, HBA > 10. Compounds
with ≤ 1 violation marked as passing. The filter was recorded but **not** used
to exclude compounds from docking: all 14 with 3D structures were docked, so
the relationship between drug-likeness and score could be examined.

## Protocol validation

Chain C (both `ATOM` and `HETATM` records, 49 heavy atoms) was extracted as the
N3 ligand, converted to PDBQT and redocked into the same box.

- Best pose: −7.05 kcal/mol
- RMSD to crystal coordinates: 7.12 Å
- Criterion: < 2.0 Å — **not met**

RMSD was computed index-wise between heavy atoms, without symmetry correction
or graph matching, so it is an upper bound. See the README for why a covalent
inhibitor is not expected to redock well under a non-covalent scoring function.

## Contact analysis

For each ligand's best-scoring pose, every receptor residue with a heavy atom
within 4.0 Å of a ligand heavy atom is recorded. Contacts are classified as
polar (N or O to N or O within 3.5 Å) or hydrophobic (C to C within 4.0 Å).

This is a distance criterion only. Hydrogen-bond assignment proper requires
hydrogen positions and donor–H–acceptor angles; neither is used, so the polar
counts are possible hydrogen bonds and should be read as an upper bound.

Output: `results/interactions.csv`, one row per compound, with the full list of
contacted residues ordered by closest approach.

## What was not done

- Covalent docking
- Molecular dynamics refinement of any pose
- Conformer ensemble generation
- Ligand efficiency normalisation
- Interaction fingerprinting or per-residue contact analysis
