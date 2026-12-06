# -*- coding: utf-8 -*-
# v5 figures 1, 2 (genomic SEM primary), 4, 5; Figure 3 = MR forest (fig3_mr_v5.py) (Figure 2 = v2 MR forest, unchanged). All values from result files via nums_v3.
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import nums_v3 as N
plt.rcParams['font.family'] = 'Liberation Sans'; plt.rcParams['font.size'] = 6.5; plt.rcParams['pdf.fonttype'] = 42; plt.rcParams['axes.linewidth'] = 0.6
OUT = '/workspace/afdep_mr/manuscript_v5/figures_nature/'
def save(fig, name):
    fig.savefig(OUT + name + '.png', dpi=300); fig.savefig(OUT + name + '.pdf'); fig.savefig(OUT + name + '.tiff', dpi=600, pil_kwargs={'compression': 'tiff_lzw'}); plt.close(fig)
def box(ax, x, y, w, h, txt, fc, fs=7, bold=False, ec='#333333'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.006,rounding_size=0.012', fc=fc, ec=ec, lw=0.8))
    ax.text(x + w/2, y + h/2, txt, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal', wrap=True)
def arrow(ax, x1, y1, x2, y2, c='#333333', lw=1.0, ls='-'):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=9, color=c, lw=lw, linestyle=ls))


# ---------------- Figure 1 (v5): study design --------------------------------
fig = plt.figure(figsize=(7.08, 5.93)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
box(ax, 0.03, 0.86, 0.94, 0.11, 'Depression GWAS without UK Biobank: MDD2025 (357 636 cases), iPSYCH–PGC (166 773 cases); secondary: Howard, FinnGen\n'
    'Cardiovascular GWAS: AF (Yuan, non-UKB; UKB AF), CAD (Aragam; FinnGen), PAD (MVP PVD),\nHF (HERMES; Shah; FinnGen), stroke (GIGASTROKE), hypertension (FinnGen), SBP, DBP', '#eeeeee', 6.2)
box(ax, 0.03, 0.70, 0.94, 0.11, 'Two competing hypotheses for the depression–AF genetic correlation:\n'
    '(1) shared cardiovascular liability (via a factor common to CAD, PAD, HF and stroke)   versus   (2) AF-specific liability', '#dbe5f1', 6.5, True)
cols = ['#c6e0b4', '#e4dfec', '#fde9d9']
heads = ['Primary. Genomic SEM', 'Complementary. MR and local', 'Exploratory. Mediation']
bodies = ['CVD factor from CAD, PAD,\nHF and stroke; AF regressed\non the factor with its own\nresidual (AF residual genetic\ncomponent)\n\nrg of depression with the factor\nand residual rg with AF (Wald CI)\n\nAF genetic variance explained\nby the factor (loading²)\n\nSensitivity: 4 depression GWASs,\nUKB AF, alternative HF/stroke,\nAF–HF residual covariance (post\nhoc), AF as 5th indicator;\nauxiliary 3-indicator model',
          'Bidirectional 2-sample MR\n(IVW, robust estimators,\nMRlap, CAUSE, LHC-MR)\n\nLAVA local rg in 2 494 blocks;\n5q31 coloc-ABF/SuSiE\n\nconjFDR shared loci in three\nevidence tiers (Bonferroni in\nindependent UKB AF; FDR or\nnominal; not independently\nreplicated)',
          'Statistical mediation by\nhypertension liability and CAD\n(MVMR; product and\ndifference methods)\n\nOverlap-aware multivariate\nnormal CIs\n\nHTN versus SBP/DBP;\ncommon-instrument-set\nsensitivity']
for i in range(3):
    x = 0.03 + i*0.32
    box(ax, x, 0.58, 0.30, 0.07, heads[i], cols[i], 7, True)
    box(ax, x, 0.15, 0.30, 0.41, bodies[i], '#ffffff', 6.5)
    arrow(ax, 0.5, 0.70, x + 0.15, 0.655)
box(ax, 0.03, 0.03, 0.94, 0.09, 'Inference: point estimates with 95% CIs; associations and decompositions of genetic covariance, not causal pathways', '#f2f2f2', 6.5)
arrow(ax, 0.5, 0.86, 0.5, 0.81)
save(fig, 'Figure1_study_design')

# ---------------- Figure 2 (v5): primary genomic SEM -------------------
R5 = '/workspace/afdep_mr/manuscript_v5/analysis/res/'
P2 = pd.read_csv(R5 + 'G2_params.csv'); S5 = pd.read_csv(R5 + 'G2_summary_v5.csv').set_index('model'); B1 = pd.read_csv(R5 + 'B1_af_variance_explained.csv')
def ld(t):
    r = P2[(P2.model == 'primary|b_free|mdd2025') & (P2.lhs == 'F') & (P2.op == '=~') & (P2.rhs == t)]; return float(r.STD_Genotype.iloc[0])
pr = S5.loc['primary|b_free|mdd2025']; ve = B1.iloc[0]
fig = plt.figure(figsize=(7.08, 6.9))
ax = fig.add_axes([0.01, 0.53, 0.50, 0.45]); ax.axis('off'); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.add_patch(plt.Circle((0.42, 0.78), 0.10, fc='#c6e0b4', ec='k', lw=0.8)); ax.text(0.42, 0.78, 'Common\nCVD factor', ha='center', va='center', fontsize=6.5)
ind = [(0.08, 'CAD\n(Aragam)', 'cad_aragam'), (0.27, 'PAD\n(MVP PVD)', 'pad_mvp'), (0.46, 'HF\n(HERMES)', 'hf_henry'), (0.65, 'Stroke\n(GIGA)', 'stroke_gs')]
for xx, lab, t in ind:
    ax.add_patch(plt.Rectangle((xx-0.075, 0.42), 0.15, 0.11, fc='#ffffff', ec='k', lw=0.8)); ax.text(xx, 0.475, lab, ha='center', va='center', fontsize=6.2)
    arrow(ax, 0.42 + (xx-0.42)*0.30, 0.68, xx, 0.535); ax.text(0.42 + (xx-0.42)*0.62 - 0.035, 0.60, f"{ld(t):.2f}", fontsize=6, ha='center', color='#375623')
ax.add_patch(plt.Rectangle((0.80, 0.70), 0.15, 0.11, fc='#fff2cc', ec='k', lw=0.8)); ax.text(0.875, 0.755, 'AF\n(Yuan)', ha='center', va='center', fontsize=6.5)
arrow(ax, 0.52, 0.78, 0.80, 0.755); ax.text(0.66, 0.80, f"{ve.loading:.2f}\n({100*ve.var_expl:.0f}% of AF h²)", fontsize=6, ha='center', color='#375623')
ax.add_patch(plt.Circle((0.875, 0.42), 0.075, fc='#fde9d9', ec='k', lw=0.8)); ax.text(0.875, 0.42, 'AF\nresidual', ha='center', va='center', fontsize=6); arrow(ax, 0.875, 0.495, 0.875, 0.70)
ax.annotate('', xy=(0.55, 0.47), xytext=(0.80, 0.735), arrowprops=dict(arrowstyle='<->', color='#7f7f7f', lw=0.8, ls=':', connectionstyle='arc3,rad=-0.3'))
ax.text(0.60, 0.63, 'AF–HF residual\ncovariance\n(post hoc)', fontsize=6, color='#7f7f7f', ha='center')
ax.add_patch(plt.Rectangle((0.245, 0.04), 0.24, 0.11, fc='#dbe5f1', ec='k', lw=0.8)); ax.text(0.365, 0.095, 'Depression\n(MDD2025)', ha='center', va='center', fontsize=6.5)
ax.annotate('', xy=(0.365, 0.69), xytext=(0.365, 0.15), arrowprops=dict(arrowstyle='<->', color='#1f4e79', lw=0.9))
ax.text(0.385, 0.27, f"rg {pr.rg_DF:.2f}\n({pr.rg_DF_lo:.2f} to {pr.rg_DF_hi:.2f})", fontsize=6.3, color='#1f4e79')
ax.annotate('', xy=(0.85, 0.35), xytext=(0.485, 0.10), arrowprops=dict(arrowstyle='<->', color='#c00000', lw=0.9, ls='--'))
ax.text(0.66, 0.11, f"residual rg {pr.resid_rg:.3f}\n({pr.resid_lo:.3f} to {pr.resid_hi:.3f})".replace('-', '−'), fontsize=6.3, color='#c00000', ha='left')
ax.text(0.0, 0.98, 'a', fontsize=7, fontweight='bold', transform=ax.transAxes)
# b: residual rg forest, prespecified vs AF–HF covariance
ax = fig.add_axes([0.66, 0.56, 0.32, 0.36])
rows = [('primary', 'mdd2025', 'MDD2025'), ('primary', 'ipsych_exclukb', 'iPSYCH–PGC'), ('primary', 'finngen_dep', 'FinnGen dep.'), ('primary', 'howard', 'Howard dep.'),
        ('ukbaf', 'mdd2025', 'UKB AF'), ('hf_fg', 'mdd2025', 'FinnGen HF'), ('hf_shah', 'mdd2025', 'Shah HF'), ('istroke', 'mdd2025', 'Ischaemic stroke')]
for i, (cn, dep, lab) in enumerate(rows):
    for j, (sp, col, mk) in enumerate([('', '#c00000', 'o'), ('afhf|', '#7f7f7f', 's')]):
        r = S5.loc[f"{cn}|{sp}b_free|{dep}"]; y = -i - (j - 0.5)*0.32 * -1
        ax.errorbar(r.resid_rg, y, xerr=[[r.resid_rg - r.resid_lo], [r.resid_hi - r.resid_rg]], fmt=mk, color=col, ms=3, lw=0.9, capsize=1.5,
                    label=(['Prespecified', '+ AF–HF residual cov.'][j] if i == 0 else None))
ax.axvline(0, color='grey', lw=0.7, ls='--'); ax.set_yticks([-i for i in range(len(rows))]); ax.set_yticklabels([r[2] for r in rows], fontsize=6.2)
ax.set_xlabel('Residual rg, depression–AF (95% CI)'); ax.spines[['top', 'right']].set_visible(False); ax.set_xlim(-0.16, 0.13)
ax.legend(frameon=False, fontsize=6, loc='lower center', bbox_to_anchor=(0.45, 1.0), ncol=1)
ax.text(-0.42, 1.04, 'b', fontsize=7, fontweight='bold', transform=ax.transAxes)
# c: AF genetic variance explained by the factor
ax = fig.add_axes([0.20, 0.17, 0.30, 0.30])
sets = [('Primary', 'Primary (Aragam'), ('UKB AF', 'UKB AF'), ('FinnGen HF', 'FinnGen HF'), ('Shah HF', 'Shah HF'), ('Ischaemic stroke', 'Ischaemic stroke')]
mods = [('AF external (prespecified)', '#375623', 'o', 'AF external'), ('AF external + AF–HF residual covariance (post hoc)', '#7f7f7f', 's', '+ AF–HF cov.'), ('AF as 5th indicator', '#a9d18e', '^', 'AF as 5th indicator')]
for i, (lab, key) in enumerate(sets):
    for j, (m, col, mk, ml) in enumerate(mods):
        r = B1[(B1.set.str.startswith(key)) & (B1.model == m)].iloc[0]; y = -i + (j - 1)*0.25 * -1
        ax.errorbar(100*r.var_expl, y, xerr=[[100*(r.var_expl - r.lo)], [100*(r.hi - r.var_expl)]], fmt=mk, color=col, ms=3, lw=0.9, capsize=1.5, label=ml if i == 0 else None)
t3 = B1[B1.model.str.startswith('Three-indicator')].iloc[0]
ax.errorbar(100*t3.var_expl, -len(sets), xerr=[[100*(t3.var_expl - t3.lo)], [100*(t3.hi - t3.var_expl)]], fmt='D', color='#bfbfbf', ms=3, lw=0.9, capsize=1.5, label='3-indicator (auxiliary)')
ax.set_yticks([-i for i in range(len(sets) + 1)]); ax.set_yticklabels([s[0] for s in sets] + ['AF–CAD–HF'], fontsize=6.2)
ax.set_xlabel('AF genetic variance explained by\nthe CVD factor (%, 95% CI)'); ax.set_xlim(0, 45); ax.spines[['top', 'right']].set_visible(False)
ax.legend(frameon=False, fontsize=6, loc='upper center', bbox_to_anchor=(0.4, -0.22), ncol=2)
ax.text(-0.45, 1.04, 'c', fontsize=7, fontweight='bold', transform=ax.transAxes)
# d: auxiliary three-indicator model and factor-free partial rg
ax = fig.add_axes([0.70, 0.17, 0.28, 0.30])
deps = ['mdd2025', 'ipsych_exclukb', 'howard', 'finngen_dep']
for j, (cname, col) in enumerate([('common factor', '#548235'), ('AF residual component', '#c00000')]):
    for i, dk in enumerate(deps):
        rr = N.gsem('primary', dk, 'AF')
        b, lo, hi = (rr.rg_dep_F, rr.F_lo, rr.F_hi) if j == 0 else (rr.rg_dep_spec, rr.spec_lo, rr.spec_hi)
        ax.errorbar(b, -i - (j - 0.5)*0.3 * -1, xerr=[[b - lo], [hi - b]], fmt='o', color=col, ms=3, lw=0.9, capsize=1.5, label=cname if i == 0 else None)
for i, dk in enumerate(deps):
    rr = N.D1D[(N.D1D.triplet == 'primary') & (N.D1D.dep == dk) & (N.D1D.target == 'AF')].iloc[0]
    ax.errorbar(rr.partial_rg, -i + 0.0, xerr=[[rr.partial_rg - rr.lo], [rr.hi - rr.partial_rg]], fmt='s', mfc='white', color='#843c0c', ms=3, lw=0.7, capsize=1.2, label='partial rg AF | CAD, HF' if i == 0 else None)
ax.axvline(0, color='grey', lw=0.7, ls='--'); ax.set_yticks([-i for i in range(4)]); ax.set_yticklabels([N.DEPN[d] for d in deps], fontsize=6.2)
ax.set_xlabel('rg with depression (95% CI)'); ax.spines[['top', 'right']].set_visible(False)
ax.set_title('Auxiliary AF–CAD–HF model', fontsize=6.5)
ax.legend(frameon=False, fontsize=6, loc='upper center', bbox_to_anchor=(0.4, -0.22), ncol=1)
ax.text(-0.42, 1.04, 'd', fontsize=7, fontweight='bold', transform=ax.transAxes)
save(fig, 'Figure2_genomicSEM_primary')
# ---------------- Figure 4: LAVA overview ------------------------------
W = N.LW.copy(); LC = N.LC
fig = plt.figure(figsize=(7.08, 6.89))
ax = fig.add_axes([0.08, 0.72, 0.38, 0.24])
tr = [('yuan', 'AF (Yuan)', '#c00000'), ('cad_aragam', 'CAD (Aragam)', '#7f6000'), ('hf_henry', 'HF (HERMES)', '#1f4e79'), ('ukbaf', 'AF (UKB)', '#e6a0a0')]
for i, (t, lab, col) in enumerate(tr):
    c = N.LAVA[t]; ax.bar(i, 100*c['fdr']/c['n'], color=col); ax.text(i, 100*c['fdr']/c['n'] + 0.4, f"{c['fdr']}/{c['n']}", ha='center', fontsize=6.0)
ax.set_xticks(range(4)); ax.set_xticklabels([l for _, l, _ in tr], fontsize=6); ax.set_ylabel('Blocks with FDR<0.05 (% of tested)')
ax.spines[['top', 'right']].set_visible(False); ax.text(-0.17, 1.04, 'a', fontsize=7, fontweight='bold', transform=ax.transAxes)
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
    rr = LCx[LCx.locus == loc].iloc[0]; ax.annotate(lab, (rr.x, rr.rho_AF), xytext=(rr.x + (-1.6e8 if loc == 891 else 4e7), rr.rho_AF + (0.55 if loc == 891 else (0.25 if rr.rho_AF > 0 else -0.2))), fontsize=6.0, arrowprops=dict(arrowstyle='-', lw=0.5))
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
M2 = pd.read_csv('/workspace/afdep_mr/manuscript_v5/analysis/res/M2_mediation_mvn.csv')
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
ax.set_xlabel('Share of MDD2025–AF association statistically accounted for\n(exploratory; %, product method)'); ax.spines[['top', 'right']].set_visible(False)
from matplotlib.lines import Line2D
h, l = ax.get_legend_handles_labels(); h += [Line2D([0], [0], color='grey', alpha=0.35, lw=2.2), Line2D([0], [0], color='grey', lw=1.0)]; l += ['95% CI, independent draws', '95% CI, overlap-aware draws']
ax.legend(h, l, frameon=False, fontsize=6, loc='lower right')
save(fig, 'Figure5_mediation_HTN_CAD')
print('figures done')
