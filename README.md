# Virtual screening against SARS-CoV-2 main protease (6LU7)

**In one sentence:** this takes 14 existing drugs, and works out by simulation
how well each one would fit into the pocket of the enzyme SARS-CoV-2 needs to
copy itself.

Fitting well in a simulation is not the same as working as a medicine, and the
most useful result here is a check that failed. Full detail below.

Structure-based virtual screening of 14 antiviral and repurposing candidates
against the SARS-CoV-2 main protease (M<sup>pro</sup> / 3CL<sup>pro</sup>),
covering ligand retrieval, drug-likeness filtering, docking, a
protocol-validation redock, and how far the score depends on ligand size.

Ram Bansal, December 2026. MSc Pharmacology and Drug Discovery, Coventry
University. Run on 16 December 2026 and reproducible from the code here.

## What came out of it

Nirmatrelvir scored best at −8.58 kcal/mol. It is the only approved
M<sup>pro</sup> inhibitor in the set and it went through the same pipeline as
everything else, so it works as a positive control.

The protocol validation did not pass, and I have left that in rather than
quietly dropping it. Redocking the co-crystallised N3 inhibitor reproduced its
crystal pose only to 7.12 Å RMSD, against a conventional 2 Å threshold. The
Validation section explains why and what it costs the results, which is less
than it first looks but not nothing.

![Predicted binding affinities](results/figures/fig1_binding_affinities.png)

## Target

| | |
| --- | --- |
| Protein | SARS-CoV-2 main protease (M<sup>pro</sup>, 3CL<sup>pro</sup>, nsp5) |
| PDB ID | [6LU7](https://www.rcsb.org/structure/6LU7) |
| Co-crystallised ligand | N3, a peptidomimetic covalent inhibitor (chain C) |
| Catalytic dyad | His41, Cys145 |
| Receptor used | Chain A protein atoms only, 2,367 atoms |

M<sup>pro</sup> cuts the viral polyproteins at eleven sites and the virus
cannot replicate without it. There is no close human homologue, which is why it
became an early antiviral target.

## Method

1. Receptor. 6LU7 from the RCSB. Chain A protein atoms kept; 84 waters, the N3
   inhibitor and 21 other heteroatoms removed. Polar hydrogens added, written
   as a rigid PDBQT.
2. Binding site. Grid box centred on the centroid of the co-crystallised N3
   inhibitor at (−10.00, 13.09, 67.80), 26 Å cube. Checked by confirming that
   both catalytic dyad atoms fall inside it: His41 NE2 is 7.0 Å from the
   centre, Cys145 SG is 6.2 Å.
3. Ligands. 18 compounds resolved by name through the PubChem PUG-REST API,
   which also supplies the descriptors for Lipinski filtering. 14 had 3D
   conformers and went forward.
4. Docking. AutoDock Vina 1.2.7, exhaustiveness 8, 9 poses per ligand, seed 42.
5. Validation. N3 pulled out of the crystal structure and redocked into the
   same box, with RMSD measured against its crystal coordinates.

## Results

| Compound | CID | Affinity (kcal/mol) | MW | LogP | Lipinski violations |
| --- | --- | --- | --- | --- | --- |
| Nirmatrelvir | 155903259 | −8.58 | 499.5 | 2.2 | 0 |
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

Ebselen, telaprevir, lopinavir and ritonavir were not docked: PubChem holds no
3D conformer for them.

Nirmatrelvir, the one drug in the set designed against this target, sits
0.76 kcal/mol clear of the next compound. Favipiravir is second from bottom,
which is what should happen, since it inhibits RdRp rather than
M<sup>pro</sup> and was included as a negative control.

Disulfiram comes last, and that score is wrong rather than informative.
Disulfiram is a reported covalent M<sup>pro</sup> inhibitor that modifies
Cys145, but Vina scores non-covalent binding only, so any covalent inhibitor
is penalised by construction. The score says something about the method, not
about the compound.

## Validation

| | |
| --- | --- |
| Best redocked pose | −7.05 kcal/mol |
| RMSD to crystal pose | 7.12 Å |
| Acceptance criterion | < 2.0 Å |
| Result | Does not pass |

The main reason is the same one that sinks disulfiram. N3 bonds to Cys145
through a Michael acceptor and Vina docks non-covalently, so the crystal pose
is not one its scoring function is built to find. In hindsight I picked a
validation ligand the method cannot reproduce by construction; a non-covalent
reference inhibitor would have been the fairer test.

Two smaller reasons compound it. The redock ran at exhaustiveness 2 instead of
8, because N3 has 49 heavy atoms and a great deal of rotatable-bond
flexibility and the run overran the time available at the default setting. And
the RMSD is computed index-wise, with no symmetry correction or atom matching,
so it is an upper bound rather than an exact figure.

So the protocol has not been shown to reproduce a known crystallographic pose,
and the poses here should be read as unvalidated. The ranking still has the
positive and negative controls behind it, and the contact analysis below is
better evidence that the box is right. But nobody has independently confirmed
the geometry, and I would not present these poses as more than a starting
point.

## Where the compounds bind

A score tells you how well a pose scored, not whether it landed in the right
part of the protein. `python/03_interactions.py` records every receptor residue
with a heavy atom within 4 Å of each best pose.

![Active-site contact map](results/figures/fig3_contact_map.png)

| | |
| --- | --- |
| Contact at least one catalytic residue | 14 / 14 |
| Contact both His41 and Cys145 | 9 / 14 |
| Most contacted residue | Cys145, in 13 of 14 |

The residues that recur across the set (Cys145, Glu166, Leu141, Met165,
Gln189, Asn142, His163, Gly143, His41, Ser144) are the canonical S1 and S2
subsite residues of M<sup>pro</sup>. The search found the real active site
rather than some arbitrary surface pocket, which is better evidence that the
box and the protocol are sound than the redock managed to provide.

In `results/interactions.csv`, chloroquine and disulfiram make no polar
contacts at all, holding position on hydrophobic contact alone, and both score
poorly. Favipiravir makes 7 contacts, fewer than anything else, which is about
what a 157 Da fragment should manage in a pocket shaped for a peptidomimetic.

Contacts are classified by distance alone. A polar contact here means an N or
O within 3.5 Å of another N or O. Assigning hydrogen bonds properly needs
hydrogen positions and donor-acceptor geometry, and neither is used, so treat
the polar counts as possible hydrogen bonds.

## The score tracks molecular size

![Affinity against molecular weight](results/figures/fig2_affinity_vs_mw.png)

Pearson r between molecular weight and affinity is −0.60 across this set.
Vina's scoring function adds up per-atom contributions, so bigger ligands tend
to collect better scores whether or not they bind better. Across a set this
varied in size, some of the ranking is just atom count. Ligand efficiency,
affinity divided by heavy atom count, would be the fairer comparison, and it
is not computed here.

## Reproducing it

```bash
Rscript R/01_fetch_structures.R   # RCSB and PubChem download, Lipinski filter
pip install vina openbabel-wheel  # docking engine and format conversion
python python/01_prepare.py       # receptor and ligand PDBQT, box definition
python python/02_dock.py 600      # docking, resumable
python python/03_interactions.py  # per-residue contact analysis
python python/04_redock_validation.py
```

The docking step is resumable: each run works through whatever is left within
its time budget, so it can go in short slices.

## Limitations

Docking ranks poses, it does not predict activity, so a good score is a
hypothesis to test rather than evidence of inhibition. The protocol validation
did not pass, as above. The receptor is rigid, so induced fit is not modelled.
There is no covalent docking, which leaves the method blind to a mechanism
that several real M<sup>pro</sup> inhibitors use. The score correlates with
ligand size at r = −0.60. Pose stability is unassessed, since no molecular
dynamics was run, and contacts are classified by distance without
hydrogen-bond geometry.

Nothing here has experimental backing: no enzymatic assay, no
IC<sub>50</sub>. The library is small and biased, 14 compounds drawn from the
repurposing literature rather than a systematic screen, each represented by a
single PubChem conformer rather than a generated ensemble.

## Software

| Tool | Version |
| --- | --- |
| AutoDock Vina (Python bindings) | 1.2.7 |
| Open Babel | 3.1.0 |
| R | 4.5.1 |
| RDKit | 2026.09.2 |
| Python | 3.10.12 |

## Research context

How this sits against published work on the same target, and why fixing its
limitations would not make it research:
[docs/research-context.md](docs/research-context.md).

## Licence

MIT for the code and documentation. The 6LU7 structure and PubChem records are
subject to their own terms.
