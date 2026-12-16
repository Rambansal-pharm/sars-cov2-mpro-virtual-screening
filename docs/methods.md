# Methods

Everything needed to repeat this exactly. Fill each bracket in from your own run.
A workflow nobody can repeat is not a result.

## Software versions

| Tool | Version | Notes |
| --- | --- | --- |
| AutoDock Vina | | `vina --version` |
| PyRx | | |
| Discovery Studio Visualizer | | |
| SwissADME | accessed [DATE] | Web tool, no version number; record the date |
| Open Babel | | If used for file conversion |

## Receptor preparation

- Structure: 6LU7, downloaded from RCSB PDB on [DATE]
- Chain retained: [A]
- Waters removed: [yes/no]
- Co-crystallised ligand N3 removed: [yes/no]
- Hetero atoms removed: [list]
- Polar hydrogens added: [yes/no]
- Charges: [Gasteiger / Kollman]
- Saved as: `data/receptor/6LU7_prepared.pdbqt`

## Grid box

Centred on the N3 binding site so the search space covers the catalytic dyad
(His41, Cys145).

| Parameter | Value |
| --- | --- |
| Centre x, y, z | |
| Size x, y, z (Å) | |
| Spacing (Å) | |
| Exhaustiveness | |
| Number of modes | |
| Energy range | |

## Ligand preparation

- Source: PubChem, downloaded [DATE]
- Format: SDF, converted to PDBQT via [tool]
- Energy minimisation: [method, force field] or none
- Rotatable bonds: left flexible / restricted

## Drug-likeness filtering

SwissADME, with these properties recorded per compound: molecular weight, LogP
(consensus), hydrogen bond donors, hydrogen bond acceptors, TPSA, rotatable
bonds, Lipinski violations, predicted GI absorption, BBB permeation, CYP
inhibition.

Filter applied: [e.g. Lipinski violations <= 1]
Compounds excluded by the filter: [n, and which]

## Protocol validation

Redocking of the co-crystallised N3 ligand:

- Performed: [yes/no]
- RMSD to crystal pose: [__] Å
- Acceptance criterion: < 2.0 Å

If not performed, state that plainly in the report's limitations. A docking
protocol that has not been shown to reproduce a known pose cannot be relied on
for the poses it predicts.

## Scoring and selection

- Primary metric: AutoDock Vina binding affinity (kcal/mol), most negative first
- Pose selection: lowest-energy mode, with ligand RMSD to the best mode checked
- Contact residues identified in Discovery Studio, with interaction type
  (hydrogen bond, hydrophobic, pi-stacking) recorded per contact

## Reproducing the run

1. Download 6LU7 from RCSB and prepare as above
2. Download the ligands by CID from `results/screening_summary.csv`
3. Filter in SwissADME
4. Load receptor and ligands into PyRx, set the grid box as above, run Vina
5. Vina logs land in `results/docking/`, one per ligand
6. Inspect top poses in Discovery Studio and export the figures
