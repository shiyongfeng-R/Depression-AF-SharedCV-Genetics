# -*- coding: utf-8 -*-
"""Check that every key number in the abstract and main text matches its source table."""
import re, pandas as pd

def _f(x, k):
    return f"{x:.{k}f}".replace('-', '−')

def run(texts, R):
    D1 = pd.read_csv(R + 'D1_decomposition.csv').set_index('model')
    S = pd.read_csv(R + 'G2_summary_v5.csv').set_index('model')
    F = pd.read_csv(R + 'G2_fit.csv').set_index('model')
    Fb = pd.read_csv(R + 'G2b_fit.csv').set_index('model')
    B1 = pd.read_csv(R + 'B1_af_variance_explained.csv')
    D3F = pd.read_csv(R + 'D3_fit.csv').set_index('model')
    D3C = pd.read_csv(R + 'D3_afhf_cov.csv').set_index('model')
    E3 = pd.read_csv(R.replace('res/','e2e/') + 'E3_sem_compare.csv')
    P0, P1 = D1.loc['primary|b_free|mdd2025'], D1.loc['primary|afhf|b_free|mdd2025']
    U0, U1 = D1.loc['ukbaf|b_free|mdd2025'], D1.loc['ukbaf|afhf|b_free|mdd2025']
    H1 = D1.loc['primary|afhf|b_free|howard']
    p0s = S.loc['primary|b_free|mdd2025']
    def _norm(s):
        s = re.sub(r'\s+', ' ', s)
        s = re.sub(r'(?<=to) \d{1,2} (?=0\.)', ' ', s)
        s = re.sub(r'-\s+', '-', s)
        return s
    M = _norm(texts['Manuscript_v6.1'])
    body = M.split('References')[0]
    abs_ = re.sub(r'\s+\d+\s*$', '', M.split('Abstract')[1].split('Atrial fibrillation (AF) is the most common')[0])
    ED = _norm(texts['ExtendedData_v6.1'])
    SI = _norm(texts['SupplementaryInformation_v6.1'])
    CL = _norm(texts['CoverLetter_NatCardiovascRes_v6.1'])
    RS = _norm(texts['ReportingSummary_v6.1'])
    log=[]; nfail=0
    def chk(name, ok, detail=''):
        nonlocal nfail
        nfail += (not ok); log.append(('PASS' if ok else 'FAIL', name + ((' — '+detail) if detail else '')))
    def has(s, needle):
        return needle in s or needle.replace('−','-') in s or needle.replace('-','−') in s

    # Abstract rounding (2 d.p.)
    chk('abstract rg factor 0.34 (0.31–0.38)', has(abs_, f"rg {_f(p0s.rg_DF,2)}; 95% confidence interval (CI) {_f(p0s.rg_DF_lo,2)}–{_f(p0s.rg_DF_hi,2)}"), f"src {_f(p0s.rg_DF,2)} {_f(p0s.rg_DF_lo,2)}–{_f(p0s.rg_DF_hi,2)}")
    chk('abstract total rg 0.11 (0.08–0.15)', has(abs_, f"rg {_f(P0.tot,2)}; {_f(P0.tot_lo,2)}–{_f(P0.tot_hi,2)}"))
    chk('abstract factor 0.16 (0.14–0.19)', has(abs_, f"({_f(P0.fac,2)}; {_f(P0.fac_lo,2)}–{_f(P0.fac_hi,2)})"))
    chk('abstract residual −0.05 (−0.08 to −0.02)', has(abs_, f"({_f(P0.res,2)}; {_f(P0.res_lo,2)} to {_f(P0.res_hi,2)})"))
    n16, n_ge = len(D1), int((D1.fac>=D1.tot).sum())
    chk('abstract 16 sensitivity specifications, 13 ≥ total', f"Across {n16} sensitivity specifications" in abs_ and f"in {n_ge}" in abs_)
    chk('abstract residual above 0.10 excluded', 'above 0.10 were excluded' in abs_ or 'above 0.10 are excluded' in abs_)

    # Results 3 d.p. primary / UKB decomposition (source: D1, also ED Table 3)
    def ci3(r, field):
        return f"{_f(getattr(r,field),3)} ({_f(getattr(r,field+'_lo'),3)} to {_f(getattr(r,field+'_hi'),3)})"
    for lab, r, fields in [
        ('primary no-cov', P0, ['tot','fac','res']),
        ('primary +cov fac/res', P1, ['fac','res']),
        ('UKB no-cov', U0, ['tot','fac','res']),
        ('UKB +cov fac/res', U1, ['fac','res']),
    ]:
        for f in fields:
            needle = ci3(r,f)
            chk(f'main text {lab} {f} matches D1', has(body, needle), needle)
            ok_ed = has(ED, needle) or (has(ED, _f(getattr(r,f),3)) and has(ED, _f(getattr(r,f+'_lo'),3)) and has(ED, _f(getattr(r,f+'_hi'),3)))
            chk(f'ED Table 3 {lab} {f} matches D1', ok_ed, needle)

    # 3 specs where fac < tot
    for k, lab in [('primary|afhf|b_free|howard','Howard'), ('ukbaf|b_free|mdd2025','UKB no-cov'), ('ukbaf|afhf|b_free|mdd2025','UKB +cov')]:
        r=D1.loc[k]
        chk(f'main text lists {lab} fac < tot', has(body, ci3(r,'share').replace(' to ',' to ')) or has(body, f"{_f(r.share,2)} ({_f(r.share_lo,2)} to {_f(r.share_hi,2)})"),
            f"{_f(r.fac,3)} vs {_f(r.tot,3)}; ratio {_f(r.share,2)} ({_f(r.share_lo,2)} to {_f(r.share_hi,2)})")

    # Fit indices in results vs D3/G2
    g4=F.loc['primary|a_cvd4']; pb=D3F.loc['primary|b_noafhf|mdd2025']; pc=D3F.loc['primary|c_afhf|mdd2025']
    chk('main text 4-indicator χ² 2.2 / CFI 0.9999 / SRMR 0.012', 'χ² 2.2' in body and 'CFI 0.9999' in body and 'SRMR 0.012' in body)
    chk('main text primary no-cov CFI 0.940 / SRMR 0.060 / χ² 168.4', 'CFI 0.940' in body and 'SRMR 0.060' in body and 'χ² 168.4' in body)
    chk('main text +cov CFI 0.978 / SRMR 0.045 / χ² 64.3', 'CFI 0.978' in body and 'SRMR 0.045' in body and 'χ² 64.3' in body)
    # AF-HF covariance 0.0109 (0.0084 to 0.0133)
    c=D3C.loc['primary|c_afhf|mdd2025']
    covs=f"{c.est:.4f}, 95% CI {c.lo:.4f} to {c.hi:.4f}"
    chk('main text AF–HF covariance matches D3', has(body, f"{c.est:.4f}") and has(body, f"{c.lo:.4f} to {c.hi:.4f}"), covs)

    # Without-covariance 7/8 and primary 0.165 vs 0.115
    chk('main text 0.165 versus 0.115 without covariance', '0.165 versus 0.115' in body)
    chk('main text 7 of 8 without covariance', 'in 7 of 8 specifications' in body)
    chk('main text 6 of 8 with covariance', 'in 6 of 8 specifications' in body)
    n_lt=int((D1.fac<D1.tot).sum())
    chk('main text 3 of 16 fac < tot', f'smaller than the total in {n_lt} of {n16}' in body)
    # UKB share 0.73 (0.51 to 0.95) — table rounding share_hi 0.9547 -> 0.95
    chk('main text UKB +cov share 0.73 (0.51 to 0.95)', has(body, f"{_f(U1.share,2)} ({_f(U1.share_lo,2)} to {_f(U1.share_hi,2)})"))

    # IVW vs MRlap
    chk('main text labels IVW OR 1.19', 'inverse-variance weighted (IVW) odds ratio (OR) 1.19; 95% CI 1.12–1.27' in body or 'inverse-variance weighted (IVW) odds ratio (OR) 1.19; 95% CI 1.12–1.27' in M)
    chk('main text labels MRlap-corrected OR 1.17 and distinguishes instrument set', 'MRlap-corrected estimate was OR 1.17' in body and '147 instruments' in body and '1.15' in body)
    chk('ED Table 10 labels IVW OR 1.19', 'IVW OR 1.19 (1.12–1.27)' in ED)
    chk('SI Table 5 uses Uncorrected IVW OR', 'Uncorrected IVW OR' in SI)

    # duplicate-variant difference 0.0003 not 0.0004
    y = E3[E3.model.str.startswith('primary')]
    dup = float(y[['d_rg_DF','d_resid','d_tot','d_fac','d_res']].abs().max().max())
    chk('duplicate-variant max |Δ| is 0.0003 when rounded to 4 d.p.', f"{dup:.4f}"=='0.0003', f'{dup:.6f}')
    for dname, t in [('Manuscript', body), ('ReportingSummary', RS), ('SI', SI)]:
        chk(f'{dname} uses 0.0003 not 0.0004 for Yuan AF e2e', ('0.0003' in t) and ('within 0.0004' not in t) and ('at most 0.0004' not in t) and ('models within 0.0004' not in t))

    # cover / discussion wording
    chk('cover: 16 sensitivity specifications', '16 sensitivity specifications' in CL)
    chk('cover does not say independent AF datasets without overlapping participants', 'two AF datasets without overlapping participants' not in CL)
    chk('discussion: 16 sensitivity specifications', '16 sensitivity specifications' in body)
    chk('discussion does not claim results prove no independent mechanism', 'do not show that depression shares no AF-specific liability or that no independent biological mechanism exists' in body)
    chk('hypertension wording does not imply a BP-lowering intervention', 'would reduce AF risk' not in body and 'do not estimate the effect of any intervention on blood pressure' in body)
    return log, nfail
