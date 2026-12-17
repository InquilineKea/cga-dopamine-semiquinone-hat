"""Read-only audit of the local HAT panel. Use the project's Python with NumPy.
Run this file beside the audit data, one level below orca_ammonium_sqo.
Only CSV files in the audit directory are written. No ORCA or network calls.
"""
from collections import Counter
from pathlib import Path
import ast
import csv
import math
import re
import sys

OUT = Path(__file__).resolve().parent
BASE = OUT.parent
ROOT = BASE.parent
PANEL = BASE / "hat_panel"
sys.path.insert(0, str(PANEL))
import analyze_panel as panel

K = 627.509474
RT10 = math.log(10) * 0.00198720425 * 310.15
PROT = RT10 * (7.4 - 11.6)


def write(name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with (OUT / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def read(path):
    b = path.read_bytes()
    if b.startswith((b'\xff\xfe', b'\xfe\xff')):
        return b.decode("utf-16", errors="replace")
    return b.decode("utf-8", errors="replace").replace('\x00', '')


def last(pattern, txt):
    matches = re.findall(pattern, txt, re.M)
    return float(matches[-1]) if matches else None


def inventory():
    entries = []
    for f in sorted(ROOT.rglob("*.out")):
        s = read(f)
        rel = f.relative_to(ROOT)
        if "ORCA TERMINATED NORMALLY" in s:
            status = "normal exit"
        elif re.fullmatch(r"(m|ts|re|pr)_dc(3c)?", f.stem) and "Iteration    Energy (Eh)" in s and re.search(
                r"^\s+1\s+(-\d+\.\d+)\s", s.split("Iteration    Energy (Eh)")[1], re.M):
            status = "one iteration recorded"
        else:
            status = "no normal exit"
        entries.append(dict(file=rel.as_posix(), panel=int(PANEL in f.parents), exit_status=status,
                            scf_warning=int('SCF NOT CONVERGED' in s),
                            converged_optimizations=s.count("THE OPTIMIZATION HAS CONVERGED"),
                            last_printed_energy_Eh=last(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", s),
                            imaginary_flags=s.count("***imaginary mode***"),
                            stability="|".join(re.findall(r"stability analysis shows that the wavefunction is (\w+)", s)),
                            bytes=f.stat().st_size))
    write("inventory", entries)
    for subset in (entries, [v for v in entries if v['panel']]):
        print(len(subset), Counter(v['exit_status'] for v in subset))
    print('non-normal outputs in panel',Counter(q['file'].split('/')[2] for q in entries
         if q['exit_status']=='no normal exit' and q['panel']))


def pop(txt, method, split, h, n, charge):
    block = txt.rsplit(method + " ATOMIC CHARGES AND SPIN POPULATIONS", 1)[1]
    items = re.findall(r"^\s*(\d+)\s+(\w+)\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)", block, re.M)[:n]
    assert [int(x[0]) for x in items] == list(range(n))
    assert items[h][1] == "H"
    data = {}
    for k, label, target in ((2, 'charge', charge), (3, 'spin', 1)):
        assert abs(sum(float(x[k]) for x in items) - target) < 0.0005
        for part, rg in (("donor", [j for j in range(split) if j != h]),
                         ("acceptor", range(split, n)), ("H", [h])):
            data[f'{method}_{part}_{label}'] = round(sum(float(items[j][k]) for j in rg), 6)
    return data


def scans():
    entries = []
    for name in ["catechol__lac", "ascorbate__laca", "catechol__sqa"]:
        d = PANEL / name
        a = dict(l.split()[:2] for l in read(d / "atoms.txt").splitlines())
        h, od, oa, q = (int(a[k]) for k in ("H", "donor_O", "acceptor_O", "charge"))
        raw = read(d / "r2_scan.out")
        assert "ORCA TERMINATED NORMALLY" in raw
        steps = raw.split("RELAXED SURFACE SCAN STEP")[1:]
        profile = [list(map(float, l.split())) for l in read(d / "r2_scan.relaxscanact.dat").splitlines() if l.strip()]
        assert len(profile) == len(steps) == 10
        emin = min(v[1] for v in profile)
        for i, (step, (dist, energy)) in enumerate(zip(steps, profile), 1):
            assert 'THE OPTIMIZATION HAS CONVERGED' in step
            assert abs(last(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", step) - energy) < 1e-7
            lines = read(d / f"r2_scan.{i:03d}.xyz").splitlines()
            n = int(lines[0])
            split = n - int(a['acc_atoms'])
            xyz = [list(map(float, l.split()[1:4])) for l in lines[2:2+n]]
            dh, ha = [math.dist(xyz[h], xyz[j]) for j in (od, oa)]
            assert abs(ha - dist) < 0.001
            row = dict(variant=name, point=i, donor_H_A=round(dh, 5), H_acceptor_A=round(ha, 5),
                       dE_from_min_kcal_mol=round((energy - emin)*K, 5), E_Eh=energy,
                       S2=last(r'Expectation value of <S\*\*2>\s*:\s*(\d+\.\d+)', step))
            for method in ["MULLIKEN", "LOEWDIN"]:
                row.update(pop(step, method, split, h, n, q))
            entries.append(row)
        print(name, entries[-1])
    write("scan_spin", entries)
    d = PANEL / "ascorbate__laca"
    paired = []
    for key, point in [('re', 2), ('pr', 10)]:
        f = d / "check_wb" / (key + "_wb.out")
        assert (f.parent / (key + ".xyz")).read_bytes() == (d / f"r2_scan.{point:03d}.xyz").read_bytes()
        v = panel.scf(f, 19, 18)
        assert v['terminated'] and v['converged'] and v['stability'][-1] == "stable"
        r = dict(point=point, E_Eh=v["E_final"], S2=v["S2"], stability=v["stability"][-1])
        for field in ("mulliken_spin","hirshfeld_spin","hirshfeld_charge"):
            r.update({f"{field}_{k}":x for k,x in v[field].items()})
        paired.append(r)
    write("ascorbate_svp", paired)
    print("paired", paired, "delta", K*(paired[1]['E_Eh'] - paired[0]['E_Eh']))


def monomers():
    props = {}
    records = []
    for d in sorted((PANEL / 'monomers').iterdir()):
        if not d.is_dir():
            continue
        f = read(d / 'r2_m_freq.out')
        assert 'ORCA TERMINATED NORMALLY' in f
        assert last(r'Temperature\s+\.\.\.\s+([\d.]+) K', f) == 310.15
        imag = f.count('***imaginary mode***')
        th = last(r'G-E\(el\)\s+\.\.\.\s+(-?\d+\.\d+) Eh', f)
        atoms = Counter(l.split()[0] for l in read(d/'m.xyz').splitlines()[2:] if l.strip())
        def qm(t):
            return tuple(int(re.search(r'^\s*'+kw+r'\s+\.{4}\s*(-?\d+)', t, re.M)[1]) for kw in
                         (r'Total Charge\s+Charge',r'Multiplicity\s+Mult'))
        q, m = qm(f)
        atoms["charge"] = q
        props[d.name] = obj = dict(formula=atoms)
        r = dict(species=d.name, charge=q, multiplicity=m, imag=imag, GE_Eh=th)
        for tag in ('r3c','wb','wb_tzd'):
            for suf in ('','_nostab'):
                file = d/f'm_{tag}{suf}.out'
                if not file.exists():
                    continue
                t = read(file)
                if 'ORCA TERMINATED NORMALLY' not in t:
                    continue
                assert qm(t)==(q,m), (d.name, tag)
                assert 'CPCM(Water)'.lower() in t.lower()
                energy = last(r'FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)', t)
                assert energy is not None and "SCF NOT CONVERGED" not in t
                r[tag+'_E_Eh'] = energy
                r[tag+'_file'] = file.name
                r[tag+'_stability'] = '|'.join(re.findall(r'stability analysis shows that the wavefunction is (\w+)',t)) or 'unverified'
                if not imag:
                    obj[tag] = energy + th
                break
        records.append(r)
    write("species", records)
    print('monomers',len(records),[x['species'] for x in records if x['imag']])
    return props


def reactions(props):
    rows = []
    def calc(label, lhs, rhs, adjust=0):
        balance = Counter()
        for mol in lhs:
            balance.update(props[mol]['formula'])
        for mol in rhs:
            balance.subtract(props[mol]['formula'])
        assert not any(balance.values()), (label, balance)
        row = dict(label=label, reactants=' + '.join(lhs), products=' + '.join(rhs),
                   HO2_minus_protonation=round(adjust, 5))
        for tag in ("r3c","wb","wb_tzd"):
            if all(tag in props[v] for v in lhs + rhs):
                val = math.fsum([props[x][tag] for x in rhs] + [-props[x][tag] for x in lhs])*K + adjust
                row[tag] = round(val, 5)
        rows.append(row)
        return row
    for donor in ('ascorbate','pmc','pyrogallol','methyl_caffeate','catechol','hydroquinone','phenol'):
        red = 'sq' if donor == 'catechol' else donor+'_rad'
        calc('H to neutral LAC radical',[donor,'lac_sq_puck'],[red,'leukoaminochrome'])
        calc('H to LAC radical anion',[donor,'lac_sqa'],[red,'leukoaminochrome_anion'])
    calc('neutral catechol to simple SQ anion',['catechol','sqa'],['sq','catecholate'])
    calc('catecholate to LAC radical anion',['catecholate','lac_sqa'],['sqa','leukoaminochrome_anion'])
    for red,ox in [('leukoaminochrome','lac_sq_puck'),('leukoaminochrome_anion','lac_sqa'),
                   ('ascorbate','ascorbate_rad')]:
        calc('H to dioxygen',[red,'O2'],[ox,'HO2_rad'])
        calc('H to superoxide',[red,'superoxide'],[ox,'HO2_anion'])
        calc('H to superoxide plus buffer protonation',[red,'superoxide'],[ox,'HO2_anion'],PROT)
    calc('ascorbate to dopamine radical',['ascorbate','da_sqz'],['ascorbate_rad','dopamine_catecholate_zw'])
    calc('ascorbate to simple SQ anion',['ascorbate','sqa'],['ascorbate_rad','catecholate'])
    calc('ascorbate to simple neutral SQ',['ascorbate','sq'],['ascorbate_rad','catechol'])
    calc('dopamine zwitterion to LAC radical anion',['dopamine_catecholate_zw','lac_sqa'],['da_sqz','leukoaminochrome_anion'])
    write("reactions", rows)
    for r in rows:
        print(r['label'],r['reactants'],*(r.get(x) for x in ['r3c','wb','wb_tzd']))
    for tag in ['r3c','wb','wb_tzd']:
        assert abs(rows[0][tag]+rows[18][tag]-rows[24][tag]) < 0.0001
        assert abs(rows[1][tag]+rows[21][tag]-rows[24][tag]) < 0.0001
    print('break-even pKa',7.4+rows[1]['wb_tzd']/RT10)


def barriers():
    raw = panel.collect()
    derived = panel.derive(raw)
    checks = []
    for name, data in raw['variants'].items():
        if not data["validated"]:
            continue
        r = derived[name]
        assert r['n_imag'] == {'re':0,'ts':1,'pr':0}
        info = dict((l.split(' ',1)[0], ast.literal_eval(l.split(' ',1)[1])) for l in data['validation'].splitlines() if l.strip())
        assert sorted(info['ends'].values()) == ['dn_minus','dn_plus']
        assert info['ts_check']['nimag']==1 and info['ts_check']['main_mode_ok']
        for st in ('re','ts','pr'):
            assert data[st]['raw']['r3c']['terminated']
            assert "ORCA TERMINATED NORMALLY" in read(PANEL/name/data[st]['freq_file'])
        entry = dict(name=name, atoms=data['n_atoms'], **info['ts_check'], **info['ends'])
        for key in ['dE‡_r3c','dE‡_r3c@ROHF','dE‡_wb','dErxn_wb','dG‡_wb','dG‡sep_1M_wb',
                    'solv_barrier_wb','dZPE‡','d(G-E)‡']:
            entry[key] = round(r[key],5)
        for g in ('re','pr'):
            x = data[g]['raw']['wb']
            assert x['terminated']
            entry[g+'_hybrid_donor_spin'] = x['hirshfeld_spin']['donor']
        for k in ('wb_acc','wb_don'):
            x = data['ts']['raw'][k]
            assert x['terminated'] and x['stability'][-1]=='stable'
            for a in ('E_final','S2','stability','hirshfeld_spin','hirshfeld_charge'):
                entry[k+'_'+a] = x[a]
        checks.append(entry)
    write("validated", checks)
    print('validated',len(checks), panel.loo(derived))
    d = PANEL/'dlpno/catechol'
    for g in ('ts','re'):
        assert raw['dlpno']['catechol'][g]['terminated']
        print(g,[p.parent.name for p in PANEL.glob('catechol*/'+g+'.xyz') if p.read_bytes()==(d/(g+'.xyz')).read_bytes()])
    print(derived['DLPNO:catechol'])


if __name__ == '__main__':
    inventory()
    scans()
    reactions(monomers())
    barriers()
