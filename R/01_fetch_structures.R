# 01_fetch_structures.R
# Retrieve the receptor and the candidate ligands from public databases.
#
# Receptor: SARS-CoV-2 main protease, PDB 6LU7, from the RCSB.
# Ligands:  resolved by name through the PubChem PUG-REST API, which also
#           returns the descriptors needed for Lipinski filtering, so no
#           cheminformatics toolkit is required for that step.

library(httr2); library(jsonlite); library(dplyr); library(purrr)

dir.create("data/receptor", recursive = TRUE, showWarnings = FALSE)
dir.create("data/ligands",  recursive = TRUE, showWarnings = FALSE)
dir.create("data/processed", recursive = TRUE, showWarnings = FALSE)

# ---- Receptor ---------------------------------------------------------------
pdb_path <- "data/receptor/6LU7.pdb"
if (!file.exists(pdb_path)) {
  message("Downloading 6LU7 from RCSB...")
  download.file("https://files.rcsb.org/download/6LU7.pdb", pdb_path,
                mode = "wb", quiet = TRUE)
}
pdb <- readLines(pdb_path, warn = FALSE)
message("6LU7: ", length(pdb), " lines, ",
        sum(grepl("^ATOM", pdb)), " protein atoms, ",
        sum(grepl("^HETATM", pdb)), " heteroatoms")

# The co-crystallised inhibitor in 6LU7 is N3. Its presence defines the pocket.
n3 <- pdb[grepl("^HETATM", pdb) & substr(pdb, 18, 20) == "02J"]
message("Co-crystallised ligand atoms found: ", length(n3))

# ---- Candidate ligands -------------------------------------------------------
# Compounds reported in the literature as docked or tested against Mpro.
compounds <- c(
  "nirmatrelvir", "ritonavir", "lopinavir", "remdesivir", "favipiravir",
  "ebselen", "disulfiram", "carmofur", "boceprevir", "telaprevir",
  "darunavir", "baicalein", "quercetin", "myricetin", "curcumin",
  "shikonin", "hydroxychloroquine", "chloroquine"
)

PUG <- "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
props <- c("MolecularFormula","MolecularWeight","CanonicalSMILES","XLogP",
           "HBondDonorCount","HBondAcceptorCount","TPSA","RotatableBondCount",
           "HeavyAtomCount","Title")

fetch_props <- function(name) {
  url <- sprintf("%s/compound/name/%s/property/%s/JSON",
                 PUG, utils::URLencode(name), paste(props, collapse = ","))
  out <- tryCatch({
    r <- request(url) |> req_timeout(45) |>
      req_error(is_error = \(x) FALSE) |> req_perform()
    if (resp_status(r) != 200) return(NULL)
    fromJSON(resp_body_string(r))$PropertyTable$Properties[1, ]
  }, error = function(e) NULL)
  Sys.sleep(0.3)
  if (is.null(out)) { message("  FAILED: ", name); return(NULL) }
  message(sprintf("  %-20s CID %-10s MW %-8s XLogP %s",
                  name, out$CID, round(as.numeric(out$MolecularWeight),1),
                  ifelse(is.null(out$XLogP), "NA", out$XLogP)))
  as_tibble(out) |> mutate(query_name = name)
}

message("\nResolving ", length(compounds), " compounds via PubChem...")
lig <- map_dfr(compounds, fetch_props)

# ---- Lipinski rule of five ----------------------------------------------------
lig <- lig |>
  mutate(
    MolecularWeight = as.numeric(MolecularWeight),
    XLogP = suppressWarnings(as.numeric(XLogP)),
    viol_mw   = MolecularWeight > 500,
    viol_logp = !is.na(XLogP) & XLogP > 5,
    viol_hbd  = HBondDonorCount > 5,
    viol_hba  = HBondAcceptorCount > 10,
    lipinski_violations = viol_mw + viol_logp + viol_hbd + viol_hba,
    passes_lipinski = lipinski_violations <= 1
  ) |>
  arrange(lipinski_violations, MolecularWeight)

write.csv(lig, "data/processed/ligand_properties.csv", row.names = FALSE)

# ---- Structure files for docking ---------------------------------------------
message("\nDownloading 3D SDF structures...")
ok <- 0
for (i in seq_len(nrow(lig))) {
  f <- sprintf("data/ligands/CID_%s.sdf", lig$CID[i])
  if (file.exists(f)) { ok <- ok + 1; next }
  u <- sprintf("%s/compound/cid/%s/SDF?record_type=3d", PUG, lig$CID[i])
  r <- tryCatch(download.file(u, f, mode = "wb", quiet = TRUE), error = function(e) 1)
  if (file.exists(f) && file.size(f) > 500) ok <- ok + 1 else unlink(f)
  Sys.sleep(0.3)
}
message("3D structures retrieved: ", ok, " of ", nrow(lig))

message("\n", strrep("-", 64))
message(nrow(lig), " compounds resolved; ",
        sum(lig$passes_lipinski), " pass Lipinski (<=1 violation)")
message("Written to data/processed/ligand_properties.csv")
print(as.data.frame(lig[, c("Title","CID","MolecularWeight","XLogP",
                            "HBondDonorCount","HBondAcceptorCount",
                            "lipinski_violations")]), row.names = FALSE)
