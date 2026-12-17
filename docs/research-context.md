# Research context

## How this compares with published work

This is a learning exercise in a crowded and very well-resourced field, and it
is worth being plain about that before anything else.

Structure-based screening against the SARS-CoV-2 main protease was one of the
most heavily worked problems of the pandemic. A group at UCSF docked 1.2
billion non-covalent lead-like molecules plus a library of 6.5 million
electrophiles against the enzyme, found 29 non-covalent and 11 covalent
inhibitors across 37 series, and confirmed the binding modes
crystallographically. Their own conclusion is the useful one here: the modest
success rate revealed weaknesses in the approach for a target as difficult as
M<sup>pro</sup>, compared with targets where it has worked better
(*Protein Sci* 2023;32:e4712, doi:10.1002/pro.4712).

Fourteen compounds on a laptop is not a contribution to that literature, and
presenting it as one would be a mistake. What the project demonstrates is that
I can assemble a structure-based workflow, validate it, and read its failures
honestly.

## What this project does not do

Each of these is a known limitation of the approach taken here, and each is
addressed in the literature.

A single rigid receptor structure is used. Selecting an ensemble of
M<sup>pro</sup> structures changes what a screen finds, and methods exist for
choosing that ensemble systematically from the crystallographic data
(*Mol Inform* 2024;43:e202300279, doi:10.1002/minf.202300279).

No covalent docking. This is the sharpest gap, because the target's best-known
inhibitors bind covalently to Cys145, and it is why the protocol validation
here failed at 7.12 Å: N3 is a covalent inhibitor and Vina scores non-covalent
binding. Large-scale covalent docking against this enzyme has been done, using
dedicated electrophile libraries.

The score tracks ligand size at r = -0.60 across this set, and ligand
efficiency is not computed, so part of the ranking is atom count rather than
affinity.

Nothing is tested experimentally. There is no enzymatic assay and no
IC<sub>50</sub> anywhere in this repository, so every number here is a
prediction.

## Would fixing these produce research?

No. Fixing all four would make this a better exercise, and none of them would
make it new. The methods are established, the target is saturated, and the
groups working on it have compute budgets that put billion-compound campaigns
within reach.

That is a reasonable thing for a portfolio project to be. It is a poor thing
for a research proposal to be, and if I were looking for a question worth
several years rather than several weeks, it would not be this one.

References above were located through PubMed.
