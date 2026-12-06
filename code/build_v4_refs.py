import re
from docx_common import REFS
# ---------- Nature reference style ----------
def fmt_ref_nature(doi):
    v = REFS[doi]; ca = v.get('cr_authors') or []; names = []
    for last, first in ca:
        if not first and last: names.append(last); continue
        ini = ' '.join(w[0] + '.' for w in re.split(r'[\s\.]+', first.replace('-', ' -')) if w and w[0].isalpha())
        names.append(f"{last}, {ini}")
    if not names:
        pa = v.get('pm_authors') or []
        for x in pa:
            parts = x.split(' '); names.append(parts[0] + ', ' + ' '.join(c + '.' for c in (parts[1] if len(parts) > 1 else '')))
        if not names: names = v.get('pm_collective') or ['Anonymous']
    a = (names[0] + ' et al.') if len(names) > 5 else (', '.join(names[:-1]) + ' & ' + names[-1] if len(names) > 1 else names[0])
    a = a.rstrip('.') + '.' if not a.endswith('et al.') else a
    title = re.sub(r'<[^>]+>', '', (v.get('pm_title') or v['cr_title'])).rstrip('.')
    jr = (v.get('pm_source') or v.get('cr_journal') or '').replace('.', '')
    yr = (v.get('pm_pubdate') or str(v['cr_year']))[:4]
    vol = v.get('pm_vol') or v.get('cr_vol') or ''
    pg = (v.get('pm_pages') or v.get('cr_page') or v.get('pm_elocation') or '').replace('-', '–')
    m = re.fullmatch(r'(\d+)–(\d+)', pg)
    if m and len(m.group(2)) < len(m.group(1)): s1, s2 = m.group(1), m.group(2); pg = f"{s1}–{s1[:len(s1)-len(s2)]}{s2}"
    pg = re.sub(r'^doi: ?\S+$', '', pg)
    return f"{a} {title}. <i>{jr}</i> <b>{vol}</b>{', ' + pg if pg else ''} ({yr})."

