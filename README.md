# Virtual screening against SARS-CoV-2 main protease (6LU7)

Structure-based virtual screening of 14 antiviral and repurposing candidates
against the SARS-CoV-2 main protease (M<sup>pro</sup> / 3CL<sup>pro</sup>),
covering ligand retrieval, drug-likeness filtering, molecular docking, a
protocol-validation redock, and analysis of the score's dependence on ligand
size.

Run on 16 December 2026 and reproducible from the code in this repository.

---

## Headline result

**Nirmatrelvir ranks first at −8.58 kcal/mol.** It is the only approved
M<sup>pro</sup> inhibitor in the set and was not treated differently from any
other compound. That is the positive control for the method.

**The protocol-validation redock did not pass.** Redocking the co-crystallised
N3 inhibitor reproduced its crystal pose at 7.12 Å RMSD, well above the
conventional 2 Å criterion. The Validation section explains why, and what it
means for the table.

![Predicted binding affinities](results/figures/fig1_binding_affinities.png)

## Target

| | |
| --- | --- |
| Protein | SARS-CoV-2 main protease (M<sup>pro</sup>, 3CL<sup>pro</sup>, nsp5) |
| PDB ID | [6LU7](https://www.rcsb.org/structure/6LU7) |
| Co-crystallised ligand | N3, a peptidomimetic **covalent** inhibitor (chain C) |
| Catalytic dyad | His41, Cys145 |
| Receptor used | Chain A protein atoms only, 2,367 atoms |

M<sup>pro</sup> cleaves the viral polyproteins at eleven sites and is essential
for replication. It has no close human homologue, which is why it became a
primary antiviral target.

## Method

1. **Receptor.** 6LU7 from the RCSB. Chain A protein atoms retained; 84 waters,
   the N3 inhibitor and 21 other heteroatoms removed. Polar hydrogens added,
   written as a rigid PDBQT.
2. **Binding site.** Grid box centred on the centroid of the co-crystallised N3
   inhibitor at (−10.00, 13.09, 67.80), 26 Å cube. **Validated** by confirming
   both catalytic dyad atoms fall inside it: His41 NE2 7.0 Å from centre,
   Cys145 SG 6.2 Å.
3. **Ligands.** 18 compounds resolved by name through the PubChem PUG-REST API,
   which also supplies the descriptors for Lipinski filtering. 14 had 3D
   conformers and were carried forward.
4. **Docking.** AutoDock Vina 1.2.7, exhaustiveness 8, 9 poses per ligand,
   seed 42.
5. **Validation.** N3 extracted from the crystal structure and redocked into
   the same box, RMSD measured against its crystal coordinates.

## Results

| Compound | CID | Affinity (kcal/mol) | MW | LogP | Lipinski violations |
| --- | --- | --- | --- | --- | --- |
| Nirmatrelvir | 155903259 | **−8.58** | 499.5 | 2.2 | 0 |
| Remdesivir | 121304016 | −7.82 | 602.6 | 1.9 | 2 |
| Baicalein | 5281605 | −7.76 | 270.2 | 1.7 | 0 |
| Quercetin | 5280343 | −7.51 | 302.2 | 1.5 | 0 |
| Myricetin | 5281672 | −7.36 | 318.2 | 1.2 | 1 |
| Darunavir | 213039 | −7.30 | 547.7 | 2.9 | 1 |
| Boceprevir | 10324367 | −7.20 | 519.7 | 3.1 | 1 |
| Curcumin | 969516 | −7.06 | 368.4 | 3.2 | 0 |
| Shikonin | 479503 | −6.64 | 288.3 | 3.0 | 0 |
| Hydroxychloroquine | 3652 | −6.00 | 335.9 | 3.6 | 0 |
| Carmofur | 2577 | −5.91 | 257.3 | 2.6 | 0 |
| Chloroquine | 2719 | −5.79 | 319.9 | 4.6 | 0 |
| Favipiravir | 492405 | −4.91 | 157.1 | −0.6 | 0 |
| Disulfiram | 3117 | −4.21 | 296.5 | 3.9 | 0 |

Not docked: ebselen, telaprevir, lopinavir and ritonavir, for which PubChem
holds no 3D conformer.

Three results read together:

- **Nirmatrelvir first.** The approved drug, designed against this target,
  separates from the next compound by 0.76 kcal/mol.
- **Favipiravir near the bottom.** It inhibits RdRp, not M<sup>pro</sup>, so a
  weak score is the expected behaviour and serves as a negative control.
- **Disulfiram last, and that is a false negative.** Disulfiram is a reported
  covalent M<sup>pro</sup> inhibitor that modifies Cys145. Vina scores
  non-covalent binding only, so a known covalent inhibitor scores poorly by
  construction. A limitation of the method, not a finding about the compound.

## Validation: the redock failed, and why that matters

| | |
| --- | --- |
| Best redocked pose | −7.05 kcal/mol |
| RMSD to crystal pose | **7.12 Å** |
| Acceptance criterion | < 2.0 Å |
| Result | **Does not pass** |

Three reasons, in order of importance:

1. **N3 is a covalent inhibitor.** It bonds to Cys145 through a Michael
   acceptor. Vina performs non-covalent docking, so the crystal pose is one the
   scoring function is not built to reproduce.
2. **Reduced exhaustiveness.** The redock ran at exhaustiveness 2 rather than 8:
   N3 has 49 heavy atoms and extensive rotatable-bond flexibility, and the run
   exceeded the available time at the default setting.
3. **The RMSD is computed index-wise**, without symmetry correction or atom
   matching, so it is an upper bound rather than a precise figure.

**What this means for the results table.** The protocol is not demonstrated to
reproduce a known crystallographic pose, so the *poses* should be treated as
unvalidated. The *ranking* keeps some support from the positive and negative
controls behaving correctly, but the honest reading is that this is a screening
exercise whose geometry has not been independently confirmed.

## Where the compounds bind

Docking scores say how well a pose scores. They do not say whether it is in the
right place. `python/03_interactions.py` records every receptor residue with a
heavy atom within 4 Å of each best pose.

![Active-site contact map](results/figures/fig3_contact_map.png)

| | |
| --- | --- |
| Contact at least one catalytic residue | **14 / 14** |
| Contact both His41 and Cys145 | **9 / 14** |
| Most contacted residue | Cys145, in 13 of 14 |

The residues recurring across the set — Cys145, Glu166, Leu141, Met165,
Gln189, Asn142, His163, Gly143, His41, Ser144 — are the canonical S1 and S2
subsite residues of M<sup>pro</sup>. The search converged on the real active
site rather than on an arbitrary surface pocket, and that is arguably stronger
evidence that the box and protocol are sound than the redock provided.

Two details worth reading from the table in `results/interactions.csv`:

- **Chloroquine and disulfiram make zero polar contacts.** Both score poorly,
  and both sit in the pocket on hydrophobic contact alone.
- **Favipiravir makes only 7 contacts**, the fewest in the set, which is what
  a 157 Da fragment in a large peptidomimetic pocket should look like.

Contact classification here is by distance only. A polar contact is an N or O
within 3.5 Å of another N or O; real hydrogen-bond assignment needs hydrogen
positions and donor–acceptor geometry, neither of which is used. These are
possible hydrogen bonds, not hydrogen bonds.

## The score tracks molecular size

![Affinity against molecular weight](results/figures/fig2_affinity_vs_mw.png)

Pearson r = **−0.60** between molecular weight and affinity across this set.
Vina's scoring function sums per-atom contributions, so larger ligands tend to
accumulate more favourable scores regardless of binding quality. Across a
size-diverse set, part of the ranking is a size effect. Ligand efficiency —
affinity divided by heavy atom count — would be the fairer comparison and is
not computed here.

## Reproducing it

```bash
Rscript R/01_fetch_structures.R   # RCSB and PubChem download, Lipinski filter
pip install vina openbabel-wheel  # docking engine and format conversion
python python/01_prepare.py       # receptor and ligand PDBQT, box definition
python python/02_dock.py 600      # docking, resumable
python python/03_interactions.py  # per-residue contact analysis
python python/04_redock_validation.py
```

The docking step is resumable: each invocation works through whatever is not
yet done within its time budget, so it can run in short slices.

## Limitations

- **Docking ranks poses; it does not predict activity.** A favourable score is
  a hypothesis for testing, not evidence of inhibition.
- **The protocol validation did not pass**, as set out above.
- **Rigid receptor**, so induced fit is not modelled.
- **No covalent docking**, which makes the method blind to a mechanism several
  real M<sup>pro</sup> inhibitors use.
- **Score correlates with ligand size** (r = −0.60 here).
- **No molecular dynamics**, so pose stability is unassessed.
- **Contacts are classified by distance only**, without hydrogen-bond geometry.
- **No experimental validation**: no enzymatic assay, no IC<sub>50</sub>.
- **Small, biased library**: 14 compounds from the repurposing literature, not
  a systematic screen.
- **Single conformer per ligand** from PubChem rather than a generated ensemble.

## Software

| Tool | Version |
| --- | --- |
| AutoDock Vina (Python bindings) | 1.2.7 |
| Open Babel | 3.1.0 |
| R | 4.5.1 |
| RDKit | 2026.09.2 |
| Python | 3.10.12 |

## Licence

MIT for the code and documentation. The 6LU7 structure and PubChem records are
subject to their own terms.
