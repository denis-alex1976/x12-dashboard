import data_loader as dl

d = dl.load_all_data(force_refresh=True)
s = dl.get_summary_cached(d['df'], force=True)

groups = {}
for code, m in s.items():
    g = m.get('coverage_group', '?')
    groups[g] = groups.get(g, 0) + 1

print('Распределение по группам:')
for g, n in sorted(groups.items()):
    print(f'  {g}: {n}')

print()

# Примеры
print('--- Примеры ---')
for target_group in ['working', 'non_working', 'other']:
    print(f'\n{target_group}:')
    count = 0
    for code, m in s.items():
        if m.get('coverage_group') == target_group:
            status = m.get('status')
            metki = m.get('metki', [])
            stability = m.get('stability')
            print(f'  {code} — {m.get("company_name", "")[:40]} | status={status} | metki={metki} | stability={stability}')
            count += 1
            if count >= 3:
                break