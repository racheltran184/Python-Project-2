"""Figures behind index.html. Run after Task 1, in the folder with dataset_cleaned.csv.

Basis: external customers, January-June (the months the repo files cover in full).
Margins use only lines with a real cost: in Dataset1 the cost column repeats the quantity.
No figure is split by year, because the year on each line is a random label (see check 1).
"""
import json
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

TEXT = ['company_code', 'customer_code', 'customer_district_code', 'item_code', 'item_class_code',
        'order_type_code', 'invoice_number', 'light_source', 'business_chain_l1_code', 'business_area_code',
        'reporting_classification', 'warehouse_code', 'salesperson_code', 'currency']
df = pd.read_csv('dataset_cleaned.csv', dtype={c: str for c in TEXT}, parse_dates=['accounting_date'], low_memory=False)
S, C, Q = 'value_sales_aud', 'value_cost_aud', 'value_quantity'

# ── Check 1: are the years real? Lines on one invoice should share one year. ──
key = ['company_code', 'customer_code', 'invoice_number']
inv = df[df[Q].notna()].assign(md=df['accounting_date'].dt.strftime('%m%d')).groupby(key).agg(
    years=('accounting_year', 'nunique'), days=('md', 'nunique'), n=('md', 'size'))
inv = inv[inv['n'] > 1]
checks = {
    'invoices_with_more_than_one_year_pct': round(100 * (inv['years'] > 1).mean(), 1),
    'expected_if_years_were_random_pct': round(100 * (1 - 0.2 ** (inv['n'] - 1)).mean(), 1),
    'invoices_with_one_month_and_day_pct': round(100 * (inv['days'] == 1).mean(), 1),
}

# ── Basis ──
internal = df['customer_district_code'].isin(['710', '720', '545'])
no_cost = (df['value_cost'] == df[Q]) & (df[Q] != 0)
h1 = df['accounting_month'] <= 6
# One $2.3M line was booked and then fully reversed; both sides are left out so it can't distort credits.
reversed_order = df[S].abs() > 1.5e6
ext = df[h1 & ~internal & ~reversed_order]
ec = df[h1 & ~internal & ~reversed_order & ~no_cost]
sold = ext[ext[S] > 0]
net, gross = ext[S].sum(), sold[S].sum()

def gm(x, C=C):
    return round(float(100 * (x[S].sum() - x[C].sum()) / x[S].sum()), 1)
def pct(v, of=net):
    return round(float(100 * v / of), 1)

D = {'checks': checks, 'ext_gm': gm(ec), 'raw_gm': gm(df[h1]), 'internal_gm': gm(df[h1 & internal & ~no_cost]),
     'internal_share': pct(df[h1 & internal][S].sum(), df[h1][S].sum()), 'costed_share': pct(ec[S].sum()),
     'ext_sales_m': round(net / 1e6, 1)}

# Monthly sales read off the team's original chart (slide 4), pooled by calendar month, AUD M
SLIDE4 = [139.6, 203.2, 218.2, 202.9, 234.4, 217.7, 227.5, 228.1, 213.4, 208.6, 210.1, 141.3]
D['season'] = [{'m': i + 1, 'share': round(100 * v / sum(SLIDE4), 1)} for i, v in enumerate(SLIDE4)]

NAMES = {'14001': 'Class 14001', 'RWY01': 'Roadway 01', 'SUR04': 'Surface 04', 'FLD03': 'Flood 03', 'TRO02': 'Troffer 02',
         'DLT01': 'Downlight 01', 'COM99': 'Components 99', 'LMP06': 'Lamps 06', 'SUR07': 'Surface 07', 'DLT02': 'Downlight 02'}
D['classes'] = [{'k': NAMES[k], 'code': k, 'v': gm(ec[ec['item_class_code'] == k]), 'share': pct(v)}
                for k, v in ext.groupby('item_class_code')[S].sum().nlargest(10).items()]
LOW = ['RWY01', 'SUR04', 'FLD03', 'TRO02', 'DLT01']
D['low_five'] = {'share': pct(ext[ext['item_class_code'].isin(LOW)][S].sum()), 'gm': gm(ec[ec['item_class_code'].isin(LOW)]),
                 'roadway_02_gm': gm(ec[ec['item_class_code'] == 'RWY02'])}

costed_sales = ec[ec[S] > 0]
D['light'] = [{'k': k.capitalize() if k != 'LED' else k, 'gp_line': round(float((g[S] - g[C]).mean())), 'gm': gm(ec[ec['light_source'] == k]),
               'line': round(float(sold[sold['light_source'] == k][S].mean())), 'share': pct(ext[ext['light_source'] == k][S].sum())}
              for k, g in costed_sales.groupby('light_source')]
orders = pd.DataFrame({'sales': sold.groupby('invoice_number')[S].sum(),
                       'led': sold['light_source'].eq('LED').groupby(sold['invoice_number']).any(),
                       'acc': sold['light_source'].eq('ACCESSORIES').groupby(sold['invoice_number']).any()})
led = orders[orders['led']]
fam = sold.pivot_table(index='customer_code', columns='light_source', values=S, aggfunc='sum').fillna(0)
trad = fam[fam['TRADITIONAL'] > 0]
never = trad[trad['LED'] == 0]
D['led'] = {'orders_with_accessories_pct': pct(led['acc'].sum(), len(led)), 'median_with': round(led[led['acc']]['sales'].median()),
            'median_without': round(led[~led['acc']]['sales'].median()), 'trad_customers': len(trad), 'never_led': len(never),
            'never_led_share': pct(never.sum().sum(), gross)}

CH = {'EDI': 'EDI (electronic reorder)', 'NOR': 'Normal order', 'PRO': 'Project order', 'PRD': 'Project, site delivery', 'PMO': 'Project, specialist brand'}
D['channels'] = [{'k': n, 'code': c, 'v': gm(ec[ec['order_type_code'] == c]), 'share': pct(ext[ext['order_type_code'] == c][S].sum())} for c, n in CH.items()]

cr = ext[ext[S] < 0]
kind = cr['order_type_code'].where(cr['order_type_code'].isin(['CRR', 'CRD', 'CPR', 'CRP']), 'OTHER')
CN = {'CRR': 'Goods returned', 'CRD': 'Price-only credit', 'OTHER': 'Other credit types', 'CPR': 'Project goods returned', 'CRP': 'Project price-only credit'}
D['credits'] = [{'k': CN[c], 'code': c, 'v': round(float(-100 * cr.loc[kind == c, S].sum() / gross), 2)} for c in CN]
D['credit_rate'] = pct(-cr[S].sum(), gross)
notes = -cr[cr['order_type_code'] == 'CRD'].groupby('invoice_number')[S].sum()
D['price_only_notes'] = {'n': len(notes), 'over_1000_n_pct': pct((notes >= 1000).sum(), len(notes)), 'over_1000_value_pct': pct(notes[notes >= 1000].sum(), notes.sum())}

cust = sold.groupby('customer_code').agg(spend=(S, 'sum'), orders=('invoice_number', 'nunique'))
cust['fifth'] = pd.qcut(cust['orders'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
D['freq'] = [{'q': int(q), 'n': len(x), 'share': pct(x['spend'].sum(), gross), 'orders': int(x['orders'].median()), 'spend': round(x['spend'].median())}
             for q, x in cust.groupby('fifth')]
b = np.polyfit(np.log(cust['orders']), np.log(cust['spend']), 1)[0]
D['freq_slope'], D['freq_r2'] = round(b, 2), round(np.corrcoef(np.log(cust['orders']), np.log(cust['spend']))[0, 1] ** 2, 2)

units = sold[sold[Q] > 0]
item = units.groupby('item_code').agg(q=(Q, 'sum'), v=(S, 'sum'))
item['p'] = item['v'] / item['q']
item['tenth'] = pd.qcut(item['q'].rank(method='first'), 10, labels=range(1, 11)).astype(int)
D['price'] = [{'d': int(d), 'p': round(float(x['p'].median()), 2), 'share': pct(x['v'].sum(), item['v'].sum()),
               'gm': gm(ec[ec['item_code'].isin(x.index)])} for d, x in item.groupby('tenth')]
D['price_per_doubling_pct'] = round(100 * (1 - 2 ** np.polyfit(np.log(item['q']), np.log(item['p']), 1)[0]))

DN = {'200': 'Sydney', '300': 'Melbourne', '400': 'Brisbane', '600': 'Perth', '500': 'Adelaide', '410': 'Townsville', '210': 'ACT/Riverina',
      '540': 'Northern Region NZ', '510': 'Darwin', '310': 'Tasmania', '530': 'South Island NZ', '535': 'Central Region NZ', '520': 'NZ specialist brand'}
D['districts'] = [{'k': DN[k], 'share': pct(x[S].sum()), 'gm': gm(ec[ec['customer_district_code'] == k]),
                   'credit': pct(-x[x[S] < 0][S].sum(), x[x[S] > 0][S].sum())} for k, x in ext.groupby('customer_district_code')]
BIG, REG = ['200', '300', '400', '600', '500'], ['410', '210', '510', '310']
z = lambda codes, f=None: gm(ec[ec['customer_district_code'].isin(codes) & (ec['light_source'].eq(f) if f else True)])
D['metro_regional'] = {n: [z(BIG, f), z(REG, f)] for n, f in [('all', None), ('Traditional', 'TRADITIONAL'), ('Accessories', 'ACCESSORIES'), ('LED', 'LED')]}
D['big_five_share'] = pct(ext[ext['customer_district_code'].isin(BIG)][S].sum())
usd = df[df['currency'] == 'USD']
D['usd'] = {'lines': len(usd), 'lines_internal': int(internal[usd.index].sum())}


# ── Range: status, concentration, roadway dependence ──
D['trad_discontinuing_pct'] = pct(ext[(ext['light_source'] == 'TRADITIONAL') & (ext['reporting_classification'] == 'DISCONTINUING')][S].sum(),
                                  ext[ext['light_source'] == 'TRADITIONAL'][S].sum())
v = sold.groupby('item_code')[S].sum().sort_values(ascending=False)
cum = v.cumsum() / v.sum()
n50, n80, half = int((cum < .5).sum() + 1), int((cum < .8).sum() + 1), len(v) // 2
D['range'] = [{'k': k, 'n': b - a, 'share': pct(v.iloc[a:b].sum(), v.sum())} for k, a, b in
              [('Core', 0, n50), ('Next', n50, n80), ('Middle', n80, half), ('Bottom half', half, len(v))]]
rw = ext['item_class_code'] == 'RWY01'
uw = 'ZZ7'  # UtilityWorks Group (anonymised name)
D['roadway'] = {'rwy01_to_utilityworks_pct': pct(ext[rw & (ext['business_chain_l1_code'] == uw)][S].sum(), ext[rw][S].sum()),
                'rwy01_gm_utilityworks': gm(ec[(ec['item_class_code'] == 'RWY01') & (ec['business_chain_l1_code'] == uw)]),
                'rwy01_gm_others': gm(ec[(ec['item_class_code'] == 'RWY01') & (ec['business_chain_l1_code'] != uw)])}
D['light_credit'] = {k: pct(-g[g[S] < 0][S].sum(), g[g[S] > 0][S].sum()) for k, g in ext.groupby('light_source')}

# ── Customers: chains, breadth, concentration ──
ref = ec.groupby('item_code')[[S, C]].sum()
ref = 100 * (1 - ref[C] / ref[S])
def mix_margin(x):
    """Margin this group would earn if each product earned its company-wide margin."""
    w = x.groupby('item_code')[S].sum()
    return round(float((w * ref.reindex(w.index)).sum() / w.sum()), 1)
CHAIN = {'MED': 'Metro Electrical', 'NES': 'NextGen Electrical', 'ZZ7': 'UtilityWorks', 'NLG': 'Nationwide Lighting', 'BPS': 'BrightPower',
         'ELC': 'ElectraCorp', 'ZZZ': 'General Suppliers', 'AEG': 'Aussie Energy'}
D['chains'] = [{'k': n, 'share': pct(sold[sold['business_chain_l1_code'] == c][S].sum(), gross), 'gm': gm(ec[ec['business_chain_l1_code'] == c]),
                'mix_gm': mix_margin(ec[ec['business_chain_l1_code'] == c])} for c, n in CHAIN.items()]
D['mix_margin_metro_regional'] = [mix_margin(ec[ec['customer_district_code'].isin(d)]) for d in (BIG, REG)]
top = cust['spend'].sort_values(ascending=False)
D['concentration'] = {'largest': pct(top.iloc[0], gross), 'top10': pct(top.head(10).sum(), gross), 'top5_chains': round(sum(sorted([c['share'] for c in D['chains']])[-5:]), 1)}
sp = sold.groupby('salesperson_code')[S].sum().sort_values(ascending=False)
D['salespeople'] = {'n': len(sp), 'top20_share': pct(sp.head(20).sum(), gross)}
info = sold.groupby('customer_code').agg(areas=('business_area_code', 'nunique'), chain=('business_chain_l1_code', lambda x: x.mode().iloc[0]),
                                         dist=('customer_district_code', lambda x: x.mode().iloc[0]))
cust = cust.join(info)
cust['band'] = pd.cut(cust['areas'], [0, 2, 5, 8, 12, 99], labels=['1-2', '3-5', '6-8', '9-12', '13+'])
D['breadth'] = [{'k': str(k), 'n': len(x), 'spend': round(x['spend'].median())} for k, x in cust.groupby('band', observed=True)]
D['areas_by_fifth'] = [int(x['areas'].median()) for _, x in cust.groupby('fifth')]
big_chain = cust[cust.groupby('chain')['spend'].transform('size') >= 20].assign(dist=lambda d: d['dist'].astype(object), chain=lambda d: d['chain'].astype(object))
COST = C; del C   # patsy needs the name C
cm = smf.ols('np.log(spend) ~ np.log(orders) + np.log(areas) + C(dist) + C(chain)', big_chain).fit(cov_type='HC3')
D['customer_model'] = {'r2': round(cm.rsquared, 2), 'orders': round(cm.params['np.log(orders)'], 2), 'areas': round(cm.params['np.log(areas)'], 2),
                       'areas_ci': [round(float(z_), 2) for z_ in cm.conf_int().loc['np.log(areas)']], 'n': int(cm.nobs)}

# ── Margin drivers: what moves margin with the other factors held equal (weighted by sales, errors clustered by customer) ──
n = ec[(ec[S] > 0) & (ec[COST] > 0) & (ec[Q] > 0)].copy()
n['m'] = (100 * (1 - n[COST] / n[S])).clip(-100, 100)
n['regional'] = n['customer_district_code'].isin(REG).astype(int)
n['nz'] = n['customer_district_code'].isin(['520', '530', '535', '540']).astype(int)
n['double_qty'] = np.log2(n[Q])
common = n['business_area_code'].value_counts().head(12).index
n['area'] = n['business_area_code'].where(n['business_area_code'].isin(common), 'OTHER').astype(object)
n['otype'] = n['order_type_code'].where(n['order_type_code'].isin(list(CH)), 'OTHER').astype(object)
n['family'] = n['light_source'].astype(object)
mm = smf.wls("m ~ C(family, Treatment('TRADITIONAL')) + C(otype, Treatment('NOR')) + regional + nz + double_qty + C(area, Treatment('SUR'))",
             n, weights=n[S]).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(n['customer_code'])[0]})
LAB = {"C(family, Treatment('TRADITIONAL'))[T.ACCESSORIES]": 'Accessories, not Traditional', "C(family, Treatment('TRADITIONAL'))[T.LED]": 'LED, not Traditional',
       "C(otype, Treatment('NOR'))[T.PRO]": 'Project, not normal order', "C(otype, Treatment('NOR'))[T.EDI]": 'EDI, not normal order',
       'regional': 'Regional, not metro', 'double_qty': 'Each doubling of quantity',
       "C(area, Treatment('SUR'))[T.LMP]": 'Lamps, not surface lights', "C(area, Treatment('SUR'))[T.FLD]": 'Floodlights, not surface lights', "C(area, Treatment('SUR'))[T.HLB]": 'High bay, not surface lights'}
ci = mm.conf_int()
D['drivers'] = [{'k': lab, 'b': round(float(mm.params[k]), 1), 'lo': round(float(ci.loc[k, 0]), 1), 'hi': round(float(ci.loc[k, 1]), 1)} for k, lab in LAB.items()]
D['drivers_r2'], D['drivers_n'] = round(mm.rsquared, 2), int(mm.nobs)

# ── Order size (margins only on orders where every line has a real cost) ──
o = sold.assign(nc=no_cost[sold.index]).groupby(['company_code', 'invoice_number']).agg(s=(S, 'sum'), c=(COST, 'sum'), nc=('nc', 'any'))
o['band'] = pd.cut(o['s'], [0, 200, 500, 2000, 10000, 1e12], labels=['Under $200', '$200-500', '$500-2,000', '$2,000-10,000', 'Over $10,000'])
f = o[~o['nc']]
D['order_size'] = [{'k': str(k), 'orders': pct(len(x), len(o)), 'share': pct(x['s'].sum(), o['s'].sum()),
                    'gm': round(float(100 * (1 - f[f['band'] == k]['c'].sum() / f[f['band'] == k]['s'].sum())), 1),
                    'gp': round(float((f[f['band'] == k]['s'] - f[f['band'] == k]['c']).mean()))} for k, x in o.groupby('band', observed=True)]

# ── Price discipline: same product, normal and EDI orders, 30+ sales lines ──
w = n[n['order_type_code'].isin(['NOR', 'EDI'])].copy()
w['p'] = w[S] / w[Q]
g = w.groupby('item_code')
w['med'], w['cnt'], w['q90'] = g['p'].transform('median'), g['p'].transform('size'), g[Q].transform(lambda x: x.quantile(.9))
w = w[w['cnt'] >= 30]
low, bulk = w['p'] < .9 * w['med'], w[Q] >= w['q90']
off = w[low & ~bulk]
D['discipline'] = {'products': int(w['item_code'].nunique()), 'covers_pct': pct(w[S].sum(), n[S].sum()), 'lines_within_10_pct': pct(((w['p'] / w['med'] - 1).abs() <= .1).sum(), len(w)),
                   'low_bulk_share': pct(w[low & bulk][S].sum(), w[S].sum()), 'low_small_share': pct(off[S].sum(), w[S].sum()),
                   'recoverable_per_100': round(float(100 * ((.9 * off['med'] - off['p']) * off[Q]).sum() / w[S].sum()), 2)}
D['below_cost_lines_pct'] = round(100 * float((n[S] < n[COST]).mean()), 2)

# ── Credits that exactly undo an earlier sale ──
k = lambda x: x['customer_code'] + '|' + x['item_code'] + '|' + x[Q].abs().round(2).astype(str) + '|' + x[S].abs().round(2).astype(str)
D['credits_matching_a_sale_pct'] = pct(cr[k(cr).isin(set(k(sold)))][S].sum(), cr[S].sum())

# ── Fulfilment: warehouse state against customer state ──
WS = {**dict.fromkeys('Q1 Q0 GQ0 CQ0 LQ0 1Q0 5Q0 1Q1 5Q1'.split(), 'QLD'), **dict.fromkeys('KN0 GN0 CN1 LN9 1N1 5N2 5N1'.split(), 'NSW/ACT'),
      **dict.fromkeys('V0 CV0 LV0 1V0 5V0'.split(), 'VIC'), **dict.fromkeys('S0 GS0 CS0 LS0 AS0 1S0 5S0 S1 CS1 LS1 1S1 5S1'.split(), 'SA/NT'),
      **dict.fromkeys('W0 GW0 CW0 LW0 1W0 5W0'.split(), 'WA'), **dict.fromkeys('T0 CT0 1T0 5T0'.split(), 'TAS'), **dict.fromkeys('FWE FW2 FA1 FA2 FWA'.split(), 'NZ')}
CS = {'200': 'NSW/ACT', '210': 'NSW/ACT', '300': 'VIC', '310': 'TAS', '400': 'QLD', '410': 'QLD', '500': 'SA/NT', '510': 'SA/NT', '600': 'WA', '520': 'NZ', '530': 'NZ', '535': 'NZ', '540': 'NZ'}
fl = sold.assign(w=sold['warehouse_code'].map(WS), c=sold['customer_district_code'].map(CS)).dropna(subset=['w'])
D['fulfil'] = {'mapped_pct': pct(fl[S].sum(), gross), 'local_pct': pct(fl[fl['w'] == fl['c']][S].sum(), fl[S].sum()),
               'nsw_share_of_interstate': pct(fl[(fl['w'] != fl['c']) & (fl['w'] == 'NSW/ACT')][S].sum(), fl[fl['w'] != fl['c']][S].sum()),
               'states': [{'k': c, 'local': pct(x[x['w'] == c][S].sum(), x[S].sum()), 'share': pct(x[S].sum(), fl[S].sum())} for c, x in fl.groupby('c')]}

# ── Price paid by customer group for the same product in a similar quantity, against all other customers ──
e = n.assign(qb=pd.cut(n[Q], [0, 2, 5, 10, 20, 50, 100, 200, 500, 1e12], labels=False))
def price_gap(mask, keys):
    a = e[mask].groupby(keys)[[S, COST, Q]].sum()
    b = e[~mask].groupby(keys).agg(s=(S, 'sum'), q=(Q, 'sum'), lines=(S, 'size'))
    j = a.join(b, how='inner')
    j = j[j['lines'] >= 3]
    return round(float(100 * (j[S].sum() / (j['s'] / j['q'] * j[Q]).sum() - 1)), 1), pct(j[S].sum(), e[mask][S].sum())
D['price_gap'] = []
for c, name in {**CHAIN, 'ZZ8': 'EndUser Solutions'}.items():
    mk = e['business_chain_l1_code'] == c
    (g1, c1), (g2, c2) = price_gap(mk, ['item_code', 'qb']), price_gap(mk, ['item_code'])
    D['price_gap'].append({'k': name, 'gap': g1, 'covers': c1, 'gap_any_qty': g2, 'covers_any_qty': c2, 'share': pct(sold[sold['business_chain_l1_code'] == c][S].sum(), gross)})
keep = e['customer_district_code'].isin(BIG + REG)
e = e[keep]
D['regional_price_gap'] = price_gap(e['customer_district_code'].isin(REG), ['item_code'])[0]
po = -cr[cr['order_type_code'] == 'CRD'].groupby('customer_code')[S].sum()
D['price_only_top10_customers_pct'] = pct(po.nlargest(10).sum(), po.sum())
FOUR = [c for c in LOW if c != 'RWY01']
D['low_four'] = {'share': pct(ext[ext['item_class_code'].isin(FOUR)][S].sum()), 'gm': gm(ec[ec['item_class_code'].isin(FOUR)])}

# ── Value at stake: a scenario, in gross profit per $100 of sales ──
m42 = D['ext_gm'] / 100
co = next(c['v'] for c in D['credits'] if c['code'] == 'CRD')
D['value'] = [
    {'k': 'Reprice or re-source four classes', 'a': '3 points more margin on them', 'v': round(D['low_four']['share'] / 100 * 3, 2)},
    {'k': 'Renegotiate UtilityWorks', 'a': '3% higher prices, same volume', 'v': round(next(c['share'] for c in D['chains'] if c['k'] == 'UtilityWorks') * .03, 2)},
    {'k': 'Lift the next fifth of customers', 'a': '10% more orders', 'v': round(D['freq'][3]['share'] / 10 * m42, 2)},
    {'k': 'Control price-only credits', 'a': 'Half of those over $1,000 stopped', 'v': round(co * D['price_only_notes']['over_1000_value_pct'] / 100 / 2, 2)},
    {'k': 'Sell LED to Traditional-only accounts', 'a': 'LED adds 5% to their spend', 'v': round(D['led']['never_led_share'] * .05 * next(l['gm'] for l in D['light'] if l['k'] == 'LED') / 100, 2)},
    {'k': 'Tighten off-list discounts', 'a': 'Half recovered, on tested products only', 'v': round(D['discipline']['recoverable_per_100'] * D['discipline']['covers_pct'] / 100 / 2, 2)}]
D['value'].sort(key=lambda x: -x['v'])

json.dump(D, open('website_figures.json', 'w'), indent=1)
print(json.dumps(D, indent=None))
