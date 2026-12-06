# Reproducibility package — Depression–AF genetics (Nature Cardiovascular Research submission, v5)

**Title:** The genetic correlation between depression and atrial fibrillation is largely captured by liability shared with other cardiovascular diseases.

**Status: internal re-run, not independent replication.** The headline numbers were re-run from scratch in a clean R session
(`Rscript --vanilla`, no cached results) by the same team that ran the original analyses (2026-12-06, Pacific/Apia time).
No individual-level data were used; all inputs are public GWAS summary statistics (accessions: Extended Data Table 1, Supplementary Table 2).

## Contents
- `code/` — analysis scripts (v4 analyses G1, M1, M2, L1, C5, R1, R1b, R2, SD1), shared helpers (`00_v2.R`, `00_config.R`, `01_helpers.R`, `helpers_s2.R`, `sub_cov.R`) and the manuscript/figure build scripts.
- `results/` — result tables used in the manuscript, Extended Data and Supplementary Data.
- `inputs/input_gwas_md5.tsv` — standardized input file names, sizes and MD5 checksums (summary statistics only; files themselves not redistributed).
- `R1_sessionInfo.txt`, `R2_log_with_sessionInfo.txt` — R 4.5.0 session and package versions.
- `LICENSE` — MIT License, Copyright (c) 2026 Yongfeng Shi.

## Headline re-run (R1, R1b, R2)
| Item | Reported | Re-run | Match |
|---|---|---|---|
| IVW OR, MDD2025 → Yuan AF (145 IVs) | 1.19 (1.12–1.27), P=4.1×10⁻⁸, mean F 41.9 | 1.19 (1.12–1.27), b=0.175247, SE 0.031953, P=4.1×10⁻⁸, F 41.9 (R2, primary pool) | exact |
| Genomic SEM rg, MDD2025 with common factor / AF-specific | 0.328 (0.292–0.364) / −0.058 (−0.098 to −0.018) | identical (refit from stored LDSC matrices; LDSC step not re-run) | exact |
| LAVA local rg, 5q31 (locus 891), MDD2025 × Yuan AF | 0.344 (0.181–0.512) | 0.347 (0.188–0.512), P=3.1×10⁻⁵ | near (input info file N/overlap) |
| HTN share, MDD2025 → UKB AF with FinnGen CAD | 18.0% | 18.03% | exact |
| conjFDR lead loci (38) | z values in Supplementary Data 3 | 38/38 z identical to input GWAS (R1b) | exact |

## IVW instrument-pool note (resolved)
An initial re-run (R1) gave OR 1.198 (1.126–1.274). Diffing the harmonised SNP tables (`results/IVW_diff_stage2_vs_rerun.csv`) showed
**identical harmonisation** for the 140 shared instruments (same effect alleles, betas and SEs; no palindromic or strand-flip differences).
The difference arises from the candidate pool used before clumping:
- **Primary (reported):** candidates restricted to variants present in Yuan AF, CAD (CARDIoGRAMplusC4D/Nikpay), CAD (FinnGen) and HF (FinnGen) and the LD reference, so that AF, CAD and HF estimates share instruments (first-stage common-instrument design).
- **Alternative:** candidates restricted only to Yuan AF → 5 of 145 instruments exchanged (primary-only rs10114466, rs12232639, rs13303, rs4247258, rs4483247; alternative-only rs112535944, rs3758178, rs4980365, rs66824127, rs9964679), OR 1.20 (1.13–1.27).
`code/R2_ivw_main_instrument_pool.R` reproduces both from the standardized files (`results/R2_ivw_instrument_pool.csv`). The primary definition is now stated in Methods; no reported numbers changed.

## Run order
1. `R2_ivw_main_instrument_pool.R` (main IVW), `R1_repro_headline.R` (headline items), `R1b_conjfdr_z.py`.
2. `G1_gsem_fit.R`, `M1_mediation_corrMC.R` → `M2_mvn_mediation.py`, `L1_loci_checks.py`, `C5_coloc_5q31.R`, `SD1_harmonized_ivs.R`.
3. Build: `fig_v4.py`, `fig2_v4.py`, `build_v4.py`, `build_si_v4.py`, `build_strobe_v4.py`, `make_sd_v4.py`.
Paths are absolute to the analysis workstation (`/workspace/afdep_mr`); adjust before running elsewhere. Random seed 20261205/20261206.
Code is available at https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (MIT License; Copyright (c) 2026 Yongfeng Shi) and will be archived at Zenodo upon acceptance. See `LICENSE`.

## Bergstedt-style four-indicator CVD factor (v4, Extended Data Table 2)
Inputs (public GWAS Catalog FTP, no access restriction; MD5 verified against EBI md5sum, see inputs/input_gwas_md5.tsv):
GCST90104539 any stroke and GCST90104540 ischaemic stroke (Mishra 2022, EUR, GRCh37), GCST90475996 MVP peripheral vascular disease EUR (Verma 2024; substitute for the van Zuydam 2021 PAD GWAS, whose full summary statistics are not public), GCST009541 HF (Shah 2020).
Run order: code/dl.sh -> python3 code/munge_v4.py <LDSC eur_w_ld_chr dir> stroke istroke pad hfshah -> Rscript --vanilla code/G2_bergstedt_4indicator.R (LDSC on 13 traits + models a, f, b, c) -> Rscript --vanilla code/G2b_bergstedt_respec.R (AF-HF residual covariance) -> results/G2_summary.csv.
Headline: CVD factor chi2 2.19 (df 2), CFI 0.9999, SRMR 0.012; AF as 5th indicator CFI 0.933, SRMR 0.072; rg(MDD2025, factor) 0.344 (0.310-0.378); residual depression-AF rg -0.057 (-0.097 to -0.017); with AF-HF residual covariance -0.022 (-0.061 to 0.017); UKB AF +0.012 (-0.039 to 0.064).

## v5 additions (major revision, 2026-12-06)
- `code/G2b_bergstedt_respec.R` (extended): AF–HF residual covariance (post hoc) for all cardiovascular sets and, in the primary set, all four depression GWASs → `results/G2b_fit.csv`, `results/G2b_params.csv`.
- `code/B1_af_variance_explained.py`: proportion of AF genetic variance explained by the common CVD factor (squared standardized loading, delta-method 95% CI) for every model → `results/B1_af_variance_explained.csv`; residual depression–AF rg with Wald z/P (no DWLS χ² difference tests) → `results/G2_summary_v5.csv`.
- `code/E1_loci_tiers.py`: evidence tiers for conjFDR loci (Tier 1 Bonferroni in independent UKB AF; Tier 2 FDR/nominal in UKB AF; Tier 3 not independently replicated) → `results/L1_loci_checks_v5_tiers.csv` (also Supplementary Data 3).
- `code/c1_factor_gwas/`: exploratory common-factor GWAS of the 4-indicator CVD factor on HapMap3 SNPs (GenomicSEM GitHub build da95d43). `mk_inputs.R` prepares inputs; `run_c1_cfgwas.R` is the script that produced the factor GWAS (run on a separate workstation, 1,122,359 SNPs, 3.66 h; log `c1_cfgwas_run.log`); `run_c1_box.R` is the equivalent single-machine script. `run_c1_magma.py` runs MAGMA v1.10 gene analysis (Neff 761,788) and GTEx v8 tissue (Ensembl IDs mapped to symbols via HPA) and HPA cell-type gene-property analyses (conditioned on average expression, Bonferroni within panel), with Howard depression and Yuan AF for comparison → `results/C1_magma_tissue_celltype.csv`, gene-level results `results/C1_cvd4_magma_genes.out`, log `results/C1_magma_run.log` (Supplementary Note 2). The factor GWAS summary statistics (80 MB) are not included here because of their size.
- Manuscript builders: `ms_text_v5.py`, `build_v5.py`, `build_si_v5.py`, `build_strobe_v5.py`, `build_rs_v5.py`, `build_cover_v5.py`, figures `fig_v5.py` (Figs 1, 2, 4, 5) and `fig3_mr_v5.py` (Fig. 3); automated QC `qc_v5.py`.
