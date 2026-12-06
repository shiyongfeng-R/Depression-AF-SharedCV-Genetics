# Reproducibility package — Depression–AF genetics (Nature Cardiovascular Research submission, v6)

**Title:** The genetic correlation between depression and atrial fibrillation is largely captured by liability shared with other cardiovascular diseases.

**Authors:** Qiang Luo, Yihang Song, Meijia Liu, Xin Zheng and Yongfeng Shi (corresponding author). The HERMES Consortium provided the heart-failure GWAS summary statistics used in this work and is thanked in the manuscript Acknowledgements; it is not a consortium author.

**Status: internal re-run, not independent replication.** All re-runs were done by the same team that ran the original analyses (2026-12-06, Pacific/Apia time), in clean R sessions (`Rscript --vanilla`, no cached results).
Exactly what was re-run, and from which starting point, is listed in the table below; only the primary four-indicator genomic SEM was re-run end to end from the input GWAS files (MD5 check → munging → LDSC → SEM).
No individual-level data were used; all inputs are public GWAS summary statistics (accessions: Extended Data Table 1, Supplementary Table 2).

**Archiving plan:** a versioned snapshot of this repository (submission version = commit d45b8dc7081c5bb0472a8f3a1a6492a82f6d8f32) will be archived at Zenodo with a DOI upon acceptance.

## Contents
- `code/` — analysis scripts (v4 analyses G1, M1, M2, L1, C5, R1, R1b, R2, SD1), shared helpers (`00_v2.R`, `00_config.R`, `01_helpers.R`, `helpers_s2.R`, `sub_cov.R`) and the manuscript/figure build scripts.
- `results/` — result tables used in the manuscript, Extended Data and Supplementary Data.
- `inputs/input_gwas_md5.tsv` — standardized input file names, sizes and MD5 checksums (summary statistics only; files themselves not redistributed).
- `R1_sessionInfo.txt`, `R2_log_with_sessionInfo.txt` — R 4.5.0 session and package versions.
- `LICENSE` — MIT License, Copyright (c) 2026 Yongfeng Shi.

## Headline re-run (R1, R1b, R2; v6 E3)
| Item | Starting point of re-run | Reported | Re-run | Match |
|---|---|---|---|---|
| **Primary four-indicator genomic SEM** (MDD2025; Yuan AF and UKB AF; ± AF–HF residual covariance), incl. rg(depression, factor), residual rg and the v6 decomposition | **Input GWAS files**: MD5 check (7/7 OK) → fresh munging → fresh multivariable LDSC → SEM (v6 E3/E3b) | e.g. rg 0.344; residual −0.057 (−0.097 to −0.017); total 0.115 = factor 0.165 + residual −0.050 | UKB AF models: identical (<1×10⁻⁶). Yuan AF models: rg 0.3441 vs 0.3441, residual −0.0566 vs −0.0567, factor component 0.1643 vs 0.1646 (max diff 0.0003) | UKB exact; Yuan near — explained (see below) |
| Same, diagnostic | Fresh LDSC with the originally used Yuan AF munged file (v6 E3c) | as above | max diff 3×10⁻⁸ | exact |
| IVW OR, MDD2025 → Yuan AF (145 IVs) | Standardized input files (R2) | 1.19 (1.12–1.27), P=4.1×10⁻⁸, mean F 41.9 | 1.19 (1.12–1.27), b=0.175247, SE 0.031953, P=4.1×10⁻⁸, F 41.9 | exact |
| Auxiliary three-indicator genomic SEM, MDD2025 with common factor / AF residual | Stored LDSC matrices (R1; LDSC step not re-run) | 0.328 (0.292–0.364) / −0.058 (−0.098 to −0.018) | identical | exact |
| Other genomic SEM sensitivity models (alternative depression/HF/stroke GWASs) | Stored LDSC matrices (refitted in v6 D1; LDSC not re-run) | Extended Data Tables 2–3 | residual rg identical to reported values in all 16 models | exact |
| LAVA local rg, 5q31 (locus 891), MDD2025 × Yuan AF | Standardized input files (R1) | 0.344 (0.181–0.512) | 0.347 (0.188–0.512), P=3.1×10⁻⁵ | near (input info file N/overlap) |
| HTN share, MDD2025 → UKB AF with FinnGen CAD | Standardized input files (R1) | 18.0% | 18.03% | exact |
| conjFDR lead loci (38) | Input GWAS z values (R1b) | z values in Supplementary Data 3 | 38/38 z identical to input GWAS | exact |

**Yuan AF difference explained.** The Yuan AF munged file used originally (`data/ldsc/yuan.sumstats.gz`) retained 9,926 duplicated rsIDs (multi-allelic records); the v6 re-munging removed them (1,213,993 vs 1,223,919 rows). This changes Yuan AF LDSC h² from 0.0769 to 0.0771 and Yuan-AF genetic correlations by ≤0.0016; re-running LDSC with the original file reproduces the published values exactly (E3c). Reported values were not changed. The other six re-munged files were identical to the originals (same variants, |ΔZ| <1×10⁻¹²).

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
Code is available at https://github.com/shiyongfeng-R/Depression-AF-SharedCV-Genetics (MIT License; Copyright (c) 2026 Yongfeng Shi; submission version = commit d45b8dc7081c5bb0472a8f3a1a6492a82f6d8f32) and will be archived at Zenodo with a DOI upon acceptance. See `LICENSE`.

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

## v6 additions (internal critique revision, 2026-12-06; no new MR, proteomic or locus analyses)
- `code/v6_e2e/D1_decomposition.R`: direct decomposition of the depression–AF genetic correlation for all 16 four-indicator specifications. With AF ~ b·F, AF residual variance e, cov(D,F)=c, cov(D,AF residual)=ψ (D standardized): total = (c·b+ψ)/√(b²+e) (equals the observed LDSC rg), factor component = c·b/√(b²+e), residual component = ψ/√(b²+e), residual rg = ψ/√e; defined parameters (`:=`) with delta-method SEs from the sandwich sampling covariance → `results/v6/D1_decomposition.csv`, compact `results/v6/V6_decomposition_table.csv`. This is a variance-component decomposition of genetic covariance, not causal mediation; the factor/total ratio can exceed 1.
- `code/v6_e2e/D2_bootstrap.R`: 1,000-draw parametric bootstrap of the LDSC covariance matrix (vech S ~ N(S, V)), seed 20261206, four MDD2025 models → `results/v6/D2_bootstrap.csv`.
- `code/v6_e2e/D3_fit_residuals.R`: refit of the already-specified primary and UKB AF models (with and without the post hoc AF–HF residual covariance) only to extract fit indices, the AF–HF residual covariance (unstandardized, Wald 95% CI) and correlation-scale residual matrices → `results/v6/D3_fit.csv`, `D3_afhf_cov.csv`, `D3_corr_residuals.csv`.
- `code/v6_e2e/E3_e2e_primary.R` (steps 1–3: MD5, munging, LDSC; it stopped at step 4 because GenomicSEM returns SEs as character), `E3b_sem_from_fresh_ldsc.R` (step 4: SEM refit from the fresh LDSC object and comparison), `E3c_yuan_dup_check.R` (diagnostic) → `results/v6/E3_*.csv`, logs `results/v6/E3*.log`.
- Headline v6 numbers (primary, MDD2025 + Yuan AF): total 0.115 (0.079–0.150) = factor 0.165 (0.143–0.186) + residual −0.050 (−0.084 to −0.015); with AF–HF covariance 0.135 (0.115–0.155) + −0.020 (−0.056 to 0.016); UKB AF with AF–HF covariance 0.161 = 0.118 (0.095–0.141) + 0.043 (−0.004 to 0.090). Largest upper 95% limit of the residual rg across 16 models: 0.095.
- Manuscript builders: `ms_text_v6.py`, `build_v6.py`, `build_si_v6.py`, `build_strobe_v6.py`, `build_rs_v6.py`, `build_cover_v6.py`, `fig_v6.py` (Fig. 2 rebuilt around the decomposition); automated QC `qc_v6.py`.
