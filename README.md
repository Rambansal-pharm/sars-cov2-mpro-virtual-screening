# Virtual screening against SARS-CoV-2 main protease (6LU7)

Structure-based virtual screening of candidate antiviral compounds against the
SARS-CoV-2 main protease (M<sup>pro</sup> / 3CL<sup>pro</sup>), covering ligand
retrieval, drug-likeness filtering, molecular docking and interaction analysis.

> **Status: template, no data.** The output files from the original internship
> work could not be located, so this repository currently contains the intended
> structure and method documentation only. No docking has been re-run and no
> results are reported here. The affinity figure previously stated in this file
> was from recollection rather than from a file, and has been removed pending a
> re-run.

**Origin.** Completed as part of a Computer-Aided Drug Design and Discovery
virtual internship (Learn to Upgrade, October 2025). Re-run and documented here
in December 2026 so the workflow is reproducible and the outputs are checkable.
It is a training exercise, documented properly, not independent research.

**Attribution.** Scaffold drafted with AI assistance as part of a self-directed
learning project.

---

## Question

Of a small set of candidate compounds, which bind the M<sup>pro</sup> active site
most favourably in docking, and do those compounds also pass standard oral
drug-likeness filters?

## Target

| | |
| --- | --- |
| Protein | SARS-CoV-2 main protease (M<sup>pro</sup>, 3CL<sup>pro</sup>, nsp5) |
| PDB ID | [6LU7](https://www.rcsb.org/structure/6LU7) |
| Resolution | 2.16 Å |
| Co-crystallised ligand | N3, a peptidomimetic inhibitor |
| Catalytic dyad | His41, Cys145 |

M<sup>pro</sup> cleaves the viral polyproteins at eleven sites and is essential
for replication. It has no close human homologue, which is why it was a primary
antiviral target, and 6LU7 is the structure most virtual screening work against
it uses.

## Method

1. **Ligand retrieval.** Candidate structures downloaded from PubChem as SDF.
   CIDs recorded in `results/screening_summary.csv`.
2. **Drug-likeness and ADME filtering.** SwissADME, recording molecular weight,
   LogP, hydrogen bond donors and acceptors, TPSA, Lipinski violations and
   predicted gastrointestinal absorption.
3. **Protein preparation.** 6LU7 downloaded from the RCSB PDB. Water molecules
   and the co-crystallised N3 ligand removed, polar hydrogens added, charges
   assigned.
4. **Docking.** PyRx with AutoDock Vina. Grid box centred on the N3 binding site
   so the search covers the catalytic dyad. Box dimensions and exhaustiveness
   recorded in `docs/methods.md`.
5. **Interaction analysis.** Top poses inspected in Discovery Studio; 2D and 3D
   interaction diagrams generated and contact residues recorded.

> **Protocol validation.** Redocking the co-crystallised N3 ligand and measuring
> RMSD against the crystal pose is the standard check that the grid box and
> parameters can reproduce a known answer. If you ran it, report the RMSD here;
> under 2 Å is the usual acceptance criterion. If you did not, say so in
> Limitations rather than leaving it unmentioned.

## Results

No results yet — see Status above. The table below is the intended format.

| CID | Compound | Affinity (kcal/mol) | MW | LogP | HBD | HBA | Lipinski violations | Key contacts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | |

> Fill one row per compound from `results/screening_summary.csv`. Sort by
> affinity, most negative first. Affinities are negative: more negative means
> more favourable predicted binding.

### Figures

| Figure | Shows |
| --- | --- |
| `results/figures/fig1_affinities.png` | Binding affinity across the screened library |
| `results/figures/fig2_top_pose.png` | Top-ranked compound in the active site |
| `results/figures/fig3_interactions_2d.png` | 2D interaction diagram for the top hit |

## Repository layout

```
data/ligands/        SDF files from PubChem
data/receptor/       6LU7 raw and prepared
results/docking/     AutoDock Vina log files, one per ligand
results/admet/       SwissADME exports
results/figures/     Interaction diagrams and plots
results/screening_summary.csv
docs/methods.md      Full parameters, for reproducibility
docs/report.md       The write-up
```

## Limitations

- **Docking ranks poses, it does not predict activity.** Scoring functions
  approximate binding free energy crudely. A favourable score is a hypothesis
  for testing, not evidence of inhibition.
- **Rigid receptor.** The protein is treated as rigid apart from the ligand,
  so induced fit is not modelled.
- **No molecular dynamics.** Pose stability over time was not assessed.
- **No experimental validation.** No enzymatic assay, no IC<sub>50</sub>, no
  cell-based confirmation.
- **Small library.** A library of this size samples chemical space very thinly
  compared with a production screen.
- **Solvation and entropy** are handled only approximately by the scoring
  function.
- **In silico ADME predictions are models,** not measurements.

## Tools

| Tool | Used for |
| --- | --- |
| PubChem | Ligand structures |
| SwissADME | Drug-likeness and ADME prediction |
| AutoDock Vina | Docking and scoring |
| PyRx | Docking workflow and batch screening |
| Discovery Studio Visualizer | Pose and interaction analysis |
| RCSB PDB | Receptor structure |

Record the version of each in `docs/methods.md`. Version numbers are the
difference between a workflow someone can repeat and one they cannot.

## Licence

MIT for the code and documentation. The PDB structure and PubChem records are
subject to their own terms; neither is redistributed here beyond what is needed
to reproduce the work.
