# -*- coding: utf-8 -*-
# v3 figures 1, 3, 4, 5 (Figure 2 = v2 MR forest, unchanged). All values from result files via nums_v3.
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import nums_v3 as N
plt.rcParams['font.family'] = 'Liberation Sans'; plt.rcParams['font.size'] = 6.5; plt.rcParams['pdf.fonttype'] = 42; plt.rcParams['axes.linewidth'] = 0.6
OUT = '/workspace/afdep_mr/manuscript_v4/figures_nature/'
def save(fig, name):
    fig.savefig(OUT + name + '.png', dpi=300); fig.savefig(OUT + name + '.pdf'); fig.savefig(OUT + name + '.tiff', dpi=600, pil_kwargs={'compression': 'tiff_lzw'}); plt.close(fig)
def box(ax, x, y, w, h, txt, fc, fs=7, bold=False, ec='#333333'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.006,rounding_size=0.012', fc=fc, ec=ec, lw=0.8))
    ax.text(x + w/2, y + h/2, txt, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal', wrap=True)
def arrow(ax, x1, y1, x2, y2, c='#333333', lw=1.0, ls='-'):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=9, color=c, lw=lw, linestyle=ls))

# ---------------- Figure 1: study design --------------------------------
fig = plt.figure(figsize=(7.08, 5.93)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
box(ax, 0.03, 0.86, 0.94, 0.11, 'Depression GWAS without UK Biobank: MDD2025 (357 636 cases), iPSYCH–PGC (166 773 cases); secondary: Howard, FinnGen\n'
    'Cardiovascular GWAS: AF (Yuan, non-UKB; UKB AF), CAD (Aragam; FinnGen), HF (HERMES; FinnGen), hypertension (FinnGen), SBP, DBP', '#eeeeee', 6.5)
box(ax, 0.03, 0.70, 0.94, 0.11, 'Bidirectional 2-sample MR (IVW, robust estimators, MRlap, Steiger, CAUSE, LHC-MR) • smoking MVMR and mediation\n'
    '• ratio of ORs for AF vs CAD and HF on a common instrument set • antidepressant drug-target MR (blood and atrial eQTL)', '#dbe5f1', 6.5)
cols = ['#c6e0b4', '#fde9d9', '#e4dfec']
heads = ['Layer 1. Genome-wide', 'Layer 2. Hypertension and CAD', 'Layer 3. Local and locus level']
bodies = ['Genomic SEM: common CVD factor\n(AF, CAD, HF) vs AF- and\nCAD-specific components\n\nFactor-free partial rg\n\nMR of depression on\nlatent components and on\nAF residual after CAD/HF\n\nSensitivity: Heywood handling,\nalternative HF/CAD/AF GWAS',
          'MVMR with hypertension\nand CAD (product and\ndifference methods)\n\nPairwise LDSC-intercept\noverlap matrix; overlap-aware\nmultivariate normal CIs\n\nHTN vs SBP/DBP; common-\ninstrument-set sensitivity\n\nCAUSE, LHC-MR, MVMR-cML',
          'LAVA local rg in 2494 blocks\n(AF vs CAD vs HF; partial rg)\nUKB AF; 5q31 coloc-ABF/SuSiE\n\nconjFDR shared loci,\nBonferroni/FDR replication,\nLD to reported AF variants\n\nPlasma pQTL SMR/HEIDI\n(UKB-PPP, deCODE, Fenland)\n\nCell-type MAGMA, atrial eQTL']
for i in range(3):
    x = 0.03 + i*0.32
    box(ax, x, 0.58, 0.30, 0.07, heads[i], cols[i], 7, True)
    box(ax, x, 0.17, 0.30, 0.39, bodies[i], '#ffffff', 6.5)
    arrow(ax, 0.5, 0.70, x + 0.15, 0.655)
box(ax, 0.03, 0.03, 0.94, 0.10, 'Question at each layer: is the genetic association of depression with AF explained by liability shared with CAD/HF,\n'
    'by hypertension liability, or by AF-specific signal in particular regions?', '#f2f2f2', 6.5)
arrow(ax, 0.5, 0.86, 0.5, 0.81)
save(fig, 'Figure1_study_design')

# ---------------- Figure 3: Genomic SEM + MR residual -------------------
fig = plt.figure(figsize=(7.08, 6.70))
ax = fig.add_axes([0.02, 0.55, 0.46, 0.42]); ax.axis('off'); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
r = N.gsem('primary', 'mdd2025', 'AF'); rc = N.gsem('primary', 'mdd2025', 'CAD')
lf = N.D1FR[(N.D1FR.triplet == 'T1_Yuan_Aragam_HERMES') & (N.D1FR.hf_resid == 'bound') & (N.D1FR.dep == 'mdd2025')].iloc[0]
ax.add_patch(plt.Circle((0.5, 0.80), 0.10, fc='#c6e0b4', ec='k', lw=0.8)); ax.text(0.5, 0.80, 'Common\nCVD factor', ha='center', va='center', fontsize=6.5)
for xx, lab, ld in [(0.15, 'AF\n(Yuan)', lf.lAF), (0.5, 'CAD\n(Aragam)', lf.lCAD), (0.85, 'HF\n(HERMES)', lf.lHF)]:
    ax.add_patch(plt.Rectangle((xx-0.09, 0.40), 0.18, 0.12, fc='#ffffff', ec='k', lw=0.8)); ax.text(xx, 0.46, lab, ha='center', va='center', fontsize=6.5)
    arrow(ax, 0.5 + (xx-0.5)*0.25, 0.70, xx, 0.525); ax.text(0.5 + (xx-0.5)*0.62 + (0.03 if xx >= 0.5 else -0.03), 0.62, f"{ld:.2f}", fontsize=6, ha='center', color='#375623')
for xx, lab in [(0.15, 'AF-\nspecific'), (0.5, 'CAD-\nspecific')]:
    ax.add_patch(plt.Circle((xx, 0.20), 0.075, fc='#fde9d9', ec='k', lw=0.8)); ax.text(xx, 0.20, lab, ha='center', va='center', fontsize=5.8); arrow(ax, xx, 0.275, xx, 0.40)
ax.text(0.15+0.10, 0.33, f"{r.load_U:.2f}", fontsize=6, color='#843c0c')
ax.add_patch(plt.Rectangle((0.72, 0.05), 0.26, 0.11, fc='#dbe5f1', ec='k', lw=0.8)); ax.text(0.85, 0.105, 'Depression\n(MDD2025)', ha='center', va='center', fontsize=6.5)
ax.annotate('', xy=(0.58, 0.75), xytext=(0.86, 0.16), arrowprops=dict(arrowstyle='<->', color='#1f4e79', lw=0.9, connectionstyle='arc3,rad=0.35'))
ax.text(0.70, 0.66, f"rg {N.m(r.rg_dep_F)}", fontsize=6.3, color="#1f4e79", ha="left")
ax.annotate('', xy=(0.225, 0.19), xytext=(0.72, 0.09), arrowprops=dict(arrowstyle='<->', color='#c00000', lw=0.9, ls='--'))
ax.text(0.40, 0.055, f"rg {N.m(r.rg_dep_spec)}", fontsize=6.3, color='#c00000', ha='center')
ax.annotate('', xy=(0.575, 0.19), xytext=(0.74, 0.16), arrowprops=dict(arrowstyle='<->', color='#7f6000', lw=0.9))
ax.text(0.66, 0.24, f"rg {N.m(rc.rg_dep_spec)}", fontsize=6.3, color='#7f6000', ha='center')
ax.text(-0.02, 0.98, 'a', fontsize=7, fontweight='bold', transform=ax.transAxes)
# B: rg common / AF-specific / CAD-specific across depression GWAS
ax = fig.add_axes([0.58, 0.60, 0.40, 0.35])
deps = ['mdd2025', 'ipsych_exclukb', 'howard', 'finngen_dep']; comps = [('common', '#548235'), ('AF-specific', '#c00000'), ('CAD-specific', '#7f6000')]
for j, (cname, col) in enumerate(comps):
    for i, dk in enumerate(deps):
        if cname == 'common': rr = N.gsem('primary', dk, 'AF'); b, lo, hi = rr.rg_dep_F, rr.F_lo, rr.F_hi
        else:
            rr = N.gsem('primary', dk, 'AF' if cname == 'AF-specific' else 'CAD'); b, lo, hi = rr.rg_dep_spec, rr.spec_lo, rr.spec_hi
        y = i + (j-1)*0.25
        ax.errorbar(b, -y, xerr=[[b-lo], [hi-b]], fmt='o', color=col, ms=3.5, lw=0.9, capsize=1.5, label=cname if i == 0 else None)
ax.axvline(0, color='grey', lw=0.7, ls='--'); ax.set_yticks([-i for i in range(4)]); ax.set_yticklabels([N.DEPN[d] for d in deps])
ax.set_xlabel('Genetic correlation with depression (95% CI)'); ax.spines[['top', 'right']].set_visible(False)
ax.legend(frameon=False, fontsize=6, loc='lower right'); ax.text(-0.30, 1.04, 'b', fontsize=7, fontweight='bold', transform=ax.transAxes)
# C: partial rg (factor-free)
ax = fig.add_axes([0.14, 0.08, 0.30, 0.36])
for j, (t, col) in enumerate([('AF', '#c00000'), ('CAD', '#7f6000'), ('HF', '#1f4e79')]):
    for i, dk in enumerate(deps):
        rr = N.D1D[(N.D1D.triplet == 'primary') & (N.D1D.dep == dk) & (N.D1D.target == t)].iloc[0]
        y = i + (j-1)*0.25
        ax.errorbar(rr.partial_rg, -y, xerr=[[rr.partial_rg-rr.lo], [rr.hi-rr.partial_rg]], fmt='s', color=col, ms=3.2, lw=0.9, capsize=1.5, label=t if i == 0 else None)
ax.axvline(0, color='grey', lw=0.7, ls='--'); ax.set_yticks([-i for i in range(4)]); ax.set_yticklabels([N.DEPN[d] for d in deps])
ax.set_xlabel('Partial rg (trait | other 2 traits)'); ax.spines[['top', 'right']].set_visible(False); ax.legend(frameon=False, fontsize=6, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=3)
ax.text(-0.40, 1.04, 'c', fontsize=7, fontweight='bold', transform=ax.transAxes)
# D: MR residual share across triplets
ax = fig.add_axes([0.72, 0.08, 0.26, 0.36])
TL = [('T1_Yuan_Aragam_HERMES', 'Yuan AF | Aragam CAD, HERMES HF'), ('T2_Yuan_Aragam_FGHF', 'Yuan AF | Aragam CAD, FinnGen HF'), ('T3_Yuan_FGCAD_FGHF', 'Yuan AF | FinnGen CAD, FinnGen HF'),
      ('T4_UKBAF_Aragam_HERMES', 'UKB AF | Aragam CAD, HERMES HF'), ('T5_UKBAF_FGCAD_FGHF', 'UKB AF | FinnGen CAD, FinnGen HF'), ('T6_UKBAF_Aragam_FGHF', 'UKB AF | Aragam CAD, FinnGen HF')]
for i, (t, lab) in enumerate(TL):
    rr = N.mres(t); col = '#1f4e79' if 'HERMES' in lab else '#c55a11'
    ax.barh(-i, rr.b_total, color='#d9d9d9', height=0.6); ax.barh(-i, rr.b_AFresid, color=col, height=0.35)
    ax.errorbar(rr.b_AFresid, -i, xerr=[[rr.b_AFresid-rr.lo], [rr.hi-rr.b_AFresid]], fmt='none', color='k', lw=0.8, capsize=1.5)
    ax.text(max(rr.b_total, rr.hi) + 0.006, -i, f"{100*rr.share:.0f}%", va='center', fontsize=6)
ax.set_yticks([-i for i in range(len(TL))]); ax.set_yticklabels([l for _, l in TL], fontsize=5.8); ax.axvline(0, color='grey', lw=0.7)
ax.set_xlabel('MDD2025 → AF (standardized β)'); ax.spines[['top', 'right']].set_visible(False); ax.set_xlim(-0.05, 0.20)
ax.text(-1.10, 1.04, 'd', fontsize=7, fontweight='bold', transform=ax.transAxes)
ax.set_title('grey, total effect; colored, AF residual after\nremoving CAD/HF liability (blue, HERMES HF)', fontsize=6)
save(fig, 'Figure3_genomicSEM_residual')

# ---------------- Figure 4: LAVA overview ------------------------------
W = N.LW.copy(); LC = N.LC
fig = plt.figure(figsize=(7.08, 6.89))
ax = fig.add_axes([0.08, 0.72, 0.38, 0.24])
tr = [('yuan', 'AF (Yuan)', '#c00000'), ('cad_aragam', 'CAD (Aragam)', '#7f6000'), ('hf_henry', 'HF (HERMES)', '#1f4e79'), ('ukbaf', 'AF (UKB)', '#e6a0a0')]
for i, (t, lab, col) in enumerate(tr):
    c = N.LAVA[t]; ax.bar(i, 100*c['fdr']/c['n'], color=col); ax.text(i, 100*c['fdr']/c['n'] + 0.4, f"{c['fdr']}/{c['n']}", ha='center', fontsize=5.8)
ax.set_xticks(range(4)); ax.set_xticklabels([l for _, l, _ in tr], fontsize=6); ax.set_ylabel('Blocks with FDR<0.05 (% of tested)')
ax.spines[['top', 'right']].set_visible(False); ax.text(-0.25, 1.04, 'a', fontsize=7, fontweight='bold', transform=ax.transAxes)
ax = fig.add_axes([0.58, 0.72, 0.38, 0.24])
for i, (t, lab, col) in enumerate(tr):
    v = W['rho_' + t].dropna(); bp = ax.boxplot(v, positions=[i], widths=0.5, patch_artist=True, showfliers=False)
    bp['boxes'][0].set_facecolor(col); bp['medians'][0].set_color('k'); ax.plot(i, v.mean(), 'D', color='w', mec='k', ms=3.5)
ax.axhline(0, color='grey', lw=0.7, ls='--'); ax.set_xticks(range(4)); ax.set_xticklabels([l for _, l, _ in tr], fontsize=6)
ax.set_ylabel('Local ρ with MDD2025 (tested blocks)'); ax.spines[['top', 'right']].set_visible(False); ax.text(-0.25, 1.04, 'b', fontsize=7, fontweight='bold', transform=ax.transAxes)
# C: genome-wide local rho MDD–AF along the genome
ax = fig.add_axes([0.08, 0.38, 0.88, 0.25])
W = W.sort_values(['chr', 'start']); off = {}; cum = 0
for c in range(1, 23):
    off[c] = cum; mx = W[W.chr == c].stop.max(); cum += (mx if pd.notna(mx) else 0) + 2e7
W['x'] = W.apply(lambda r: off[r.chr] + (r.start + r.stop)/2, axis=1)
t = W[W.p_yuan.notna()]
ax.scatter(t.x, t.rho_yuan, s=4, c=np.where(t.chr % 2 == 0, '#9e9e9e', '#cfcfcf'), lw=0)
clsc = {'CVD-silent': '#7030a0', 'partial-rg FDR': '#c00000', 'partial-rg nominal only': '#f4b183', 'shared': '#1f4e79'}
LCx = LC.merge(W[['locus', 'x']], on='locus')
for k, col in clsc.items():
    s = LCx[LCx.class_ == k]; ax.scatter(s.x, s.rho_AF, s=16, color=col, label=f"FDR<0.05: {k} ({len(s)})", edgecolor='k', lw=0.3, zorder=3)
for loc, lab in [(891, '5q31 KLHL3/CTNNA1/EGR1'), (1678, '11q13 ANO1/CTTN'), (1096, '7p22 MAD1L1')]:
    rr = LCx[LCx.locus == loc].iloc[0]; ax.annotate(lab, (rr.x, rr.rho_AF), xytext=(rr.x + 4e7, rr.rho_AF + (0.25 if rr.rho_AF > 0 else -0.2)), fontsize=5.8, arrowprops=dict(arrowstyle='-', lw=0.5))
ax.set_xticks([off[c] + (W[W.chr == c].stop.max())/2 for c in range(1, 23)]); ax.set_xticklabels([str(c) for c in range(1, 23)], fontsize=6)
ax.axhline(0, color='grey', lw=0.6); ax.set_ylabel('Local ρ, MDD2025–AF (Yuan)'); ax.set_xlabel('Chromosome'); ax.set_ylim(-1.15, 1.25)
ax.legend(frameon=False, fontsize=6, ncol=4, loc='upper center', bbox_to_anchor=(0.5, 1.17)); ax.spines[['top', 'right']].set_visible(False)
ax.text(-0.06, 1.10, 'c', fontsize=7, fontweight='bold', transform=ax.transAxes)
# D: 5q31 and 11q13 detail
ax = fig.add_axes([0.30, 0.06, 0.62, 0.22])
items = []
b = N.B5Q
items += [('5q31: AF (Yuan)', b.rho_AF, b.lo_AF, b.hi_AF, '#c00000'), ('5q31: HF (HERMES)', b.rho_HF, np.nan, np.nan, '#1f4e79'),
          ('5q31: AF | HF (partial)', b.pcor, b.pcor_lo, b.pcor_hi, '#843c0c')]
w5 = N.LW[N.LW.locus == 891].iloc[0]; items.append(('5q31: AF (UKB replication)', w5.rho_ukbaf, w5['rho.lower_ukbaf'], w5['rho.upper_ukbaf'], '#e6a0a0'))
w5h = w5; items[1] = ('5q31: HF (HERMES)', w5h.rho_hf_henry, w5h['rho.lower_hf_henry'], w5h['rho.upper_hf_henry'], '#1f4e79')
w11 = N.LW[N.LW.locus == 1678].iloc[0]
items += [('11q13: AF (Yuan)', w11.rho_yuan, w11['rho.lower_yuan'], w11['rho.upper_yuan'], '#c00000'), ('11q13: AF (UKB replication)', w11.rho_ukbaf, w11['rho.lower_ukbaf'], w11['rho.upper_ukbaf'], '#e6a0a0')]
for i, (lab, v, lo, hi, col) in enumerate(items):
    ax.errorbar(v, -i, xerr=[[v-lo], [hi-v]] if pd.notna(lo) else None, fmt='o', color=col, ms=4, lw=1, capsize=2)
ax.set_yticks([-i for i in range(len(items))]); ax.set_yticklabels([x[0] for x in items], fontsize=6.3); ax.axvline(0, color='grey', lw=0.7, ls='--')
ax.set_xlabel('Local ρ with MDD2025 (95% CI)'); ax.set_xlim(-1.05, 1.05); ax.spines[['top', 'right']].set_visible(False)
ax.text(-0.42, 1.04, 'd', fontsize=7, fontweight='bold', transform=ax.transAxes)
save(fig, 'Figure4_LAVA_local')


# ---------------- Figure 5 (v4): mediation with independent vs overlap-aware CIs ----------------
M2 = pd.read_csv('/workspace/afdep_mr/manuscript_v4/analysis/res/M2_mediation_mvn.csv')
fig = plt.figure(figsize=(7.08, 3.6)); ax = fig.add_axes([0.30, 0.15, 0.66, 0.80])
pairs = [('yuan', 'cad_aragam', 'Yuan AF + Aragam CAD'), ('yuan', 'cad_fg', 'Yuan AF + FinnGen CAD'), ('ukbaf', 'cad_aragam', 'UKB AF + Aragam CAD'), ('ukbaf', 'cad_fg', 'UKB AF + FinnGen CAD\n(no AF–CAD overlap)')]
cols = {'prop_htn': '#c55a11', 'prop_cad': '#7f6000', 'joint': '#1f4e79'}; labs = {'prop_htn': 'Hypertension', 'prop_cad': 'CAD', 'joint': 'Joint (HTN + CAD)'}
y = 0; yt = []; yl = []
for ou, cad, lab in pairs:
    for j, q in enumerate(['prop_htn', 'prop_cad', 'joint']):
        yy = y - j*0.28
        a = M2[(M2.outcome == ou) & (M2.cad == cad) & (M2.quantity == q) & (M2.scenario == 'v3 independent')].iloc[0]
        b = M2[(M2.outcome == ou) & (M2.cad == cad) & (M2.quantity == q) & (M2.scenario == 'cor')].iloc[0]
        ax.plot([100*a.lo, 100*a.hi], [yy + 0.07]*2, color=cols[q], alpha=0.35, lw=2.2, solid_capstyle='butt')
        ax.plot([100*b.lo, 100*b.hi], [yy - 0.05]*2, color=cols[q], lw=1.0)
        ax.plot(100*a.est, yy, 'o', color=cols[q], ms=3, label=labs[q] if y == 0 else None)
    yt.append(y - 0.28); yl.append(lab); y -= 1.2
ax.axvline(0, color='grey', lw=0.6, ls='--'); ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=6.5)
ax.set_xlabel('Share of MDD2025–AF association accounted for (%, product method)'); ax.spines[['top', 'right']].set_visible(False)
from matplotlib.lines import Line2D
h, l = ax.get_legend_handles_labels(); h += [Line2D([0], [0], color='grey', alpha=0.35, lw=2.2), Line2D([0], [0], color='grey', lw=1.0)]; l += ['95% CI, independent draws', '95% CI, overlap-aware draws']
ax.legend(h, l, frameon=False, fontsize=6, loc='lower right')
save(fig, 'Figure5_mediation_HTN_CAD')
print('figures done')
