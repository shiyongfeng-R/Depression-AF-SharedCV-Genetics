# -*- coding: utf-8 -*-
"""Cross-reference audit for v6.1: every S-section, SI Note, ED table/fig, SI table cited in the package must exist."""
import re, sys
from collections import defaultdict

DOCS_ORDER = ['Manuscript_v6.1', 'ExtendedData_v6.1', 'SupplementaryInformation_v6.1',
              'STROBE-MR_v6.1', 'ReportingSummary_v6.1', 'CoverLetter_NatCardiovascRes_v6.1']

# Defined identifiers are filled from headings in SI/ED/MS after PDFs are built.
def headings(texts):
    defined = set()
    si = texts['SupplementaryInformation_v6.1']
    ed = texts['ExtendedData_v6.1']
    ms = texts['Manuscript_v6.1']
    for n in re.findall(r'Supplementary Note\s+(\d+)\s*\|', si):
        defined.add(('Note', int(n), '0'))
    for a,b in re.findall(r'Supplementary Table\s+(\d+)(?:\.(\d+))?', si):
        defined.add(('SITable', int(a), b or '0'))
    for n in re.findall(r'^S(\d+)[\.\s]', si, re.M):
        defined.add(('S', int(n), '0'))
    # methods TOC lines "  S1. ..."
    for n in re.findall(r'\bS(\d+)\.\s', si):
        defined.add(('S', int(n), '0'))
    for n in re.findall(r'Extended Data Table\s+(\d+)\s*\|', ed):
        defined.add(('ED', int(n), '0'))
    for n in re.findall(r'(?m)^\s*Fig(?:ure)?\.?\s+(\d+)\s*\|', ms):
        defined.add(('Fig', int(n), '0'))
    # main tables
    for n in re.findall(r'(?m)^\s*Table\s+(\d+)\s*\|', ms):
        defined.add(('Table', int(n), '0'))
    return defined

def _expand_span(nums_text):
    """'2–5' or '2, 3 and 5' or '3.4–3.6' -> list of (major, minor)."""
    out = []
    parts = re.split(r',\s*|\s+and\s+', nums_text.strip())
    for p in parts:
        p = p.strip()
        if not p: continue
        m = re.match(r'(\d+)(?:\.(\d+))?\s*[–-]\s*(\d+)(?:\.(\d+))?$', p)
        if m:
            a, am, b, bm = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
            if am or bm:
                # 3.4–3.6
                am = int(am or 0); bm = int(bm or 0)
                if a == b:
                    for k in range(am, bm+1): out.append((a, str(k)))
                else:
                    out.append((a, str(am))); out.append((b, str(bm)))
            else:
                for k in range(a, b+1): out.append((k, '0'))
        else:
            m = re.match(r'(\d+)(?:\.(\d+))?$', p)
            if m: out.append((int(m.group(1)), m.group(2) or '0'))
    return out

def citations(text):
    refs = []
    # Supplementary Methods S1 / S3 and S6
    for m in re.finditer(r'Supplementary Methods\s+(S?\d+(?:\s+and\s+S?\d+)?)', text):
        for n in re.findall(r'\d+', m.group(1)):
            refs.append(('S', int(n), '0', m.group(0)))
    # Standalone "Methods S6" after we already have Supplementary
    for m in re.finditer(r'Methods\s+S(\d+)', text):
        refs.append(('S', int(m.group(1)), '0', m.group(0)))
    for m in re.finditer(r'Supplementary Notes?\s+([0-9,–and\s]+)', text):
        for a,b in _expand_span(m.group(1)):
            refs.append(('Note', a, b, m.group(0)))
    for m in re.finditer(r'Supplementary Tables?\s+([0-9.,–and\s]+)', text):
        # stop at first letter
        span = re.split(r'(?<=\d)\s+(?=[A-Z(])', m.group(1), maxsplit=1)[0]
        for a,b in _expand_span(span):
            refs.append(('SITable', a, b, m.group(0)[:80]))
    for m in re.finditer(r'Supplementary Data\s+([0-9,–and\s]+)', text):
        for a,b in _expand_span(m.group(1)):
            refs.append(('Data', a, b, m.group(0)))
    for m in re.finditer(r'Extended Data Tables?\s+([0-9,–and\s]+)', text):
        span = re.split(r'(?<=\d)\s+(?=[A-Z(])', m.group(1), maxsplit=1)[0]
        for a,b in _expand_span(span):
            refs.append(('ED', a, b, m.group(0)[:80]))
    return refs

def run(texts):
    defined = headings(texts)
    # Data 1-4 are files, not SI headings
    for i in range(1,5):
        defined.add(('Data', i, '0'))
    log = []; nfail = 0
    # Required headings
    for req in [('Note',1,'0'),('Note',2,'0'),('Note',3,'0'),
                ('S',1,'0'),('S',2,'0'),('S',3,'0'),('S',4,'0'),('S',5,'0'),('S',6,'0'),
                ('ED',1,'0'),('ED',10,'0'),
                ('SITable',3,'1'),('SITable',3,'2'),('SITable',3,'3'),
                ('SITable',3,'4'),('SITable',3,'5'),('SITable',3,'6'),
                ('Table',1,'0'),('Table',2,'0')]:
        ok = req in defined or (req[0]=='ED' and any(k[0]=='ED' and k[1]==req[1] for k in defined))
        if req[0]=='ED':
            ok = ('ED', req[1], '0') in defined
        log.append(('PASS' if ok else 'FAIL', f'defined {req[0]} {req[1]}' + (f'.{req[2]}' if req[2]!='0' else '')))
        nfail += (not ok)
    dangling = []
    for doc, t in texts.items():
        for kind, a, b, snippet in citations(t):
            key = (kind, a, b)
            # SITable 3.0 is OK if any 3.x exists or table 3 exists
            ok = key in defined
            if not ok and kind=='SITable' and b=='0':
                ok = any(k[0]=='SITable' and k[1]==a for k in defined)
            if not ok and kind=='S' and b=='0':
                ok = ('S', a, '0') in defined
            if not ok:
                dangling.append((doc, kind, a, b, snippet))
    for item in dangling:
        log.append(('FAIL', f"{item[0]}: dangling {item[1]} {item[2]}" + (f'.{item[3]}' if item[3]!='0' else '') + f" ({item[4]})"))
        nfail += 1
    if not dangling:
        log.append(('PASS', 'no dangling Supplementary/ED/Note/Methods-S cross-references'))
    return log, nfail, defined, dangling

if __name__ == '__main__':
    print('import and call run(texts) from qc_v6_1.py')
