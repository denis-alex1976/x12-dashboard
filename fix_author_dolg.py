import shutil
from datetime import datetime

ts = datetime.now().strftime('%Y%m%d_%H%M%S')
bak = f'data_loader.py.bak_{ts}'
shutil.copy('data_loader.py', bak)
print(f'Бэкап: {bak}')

with open('data_loader.py', 'r', encoding='utf-8') as f:
    text = f.read()

# === 1. Добавить хелпер format_debt_authors ===
helper_code = '''

def format_debt_authors(m):
    """
    Возвращает строку «Автор долга» для предприятия.
    Пусто, если долг полностью на основном менеджере.
    Иначе: «Основной сумма + Подменный1 сумма + ...».
    Основной — всегда первый (даже с суммой 0).
    Суммы — целые, разделитель тысяч — пробел.
    """
    active = m.get('active_manager') or m.get('manager')
    dbm = m.get('debt_by_manager') or {}
    if not active or not dbm:
        return ''
    if len(dbm) == 1 and active in dbm:
        return ''
    parts = []
    active_sum = dbm.get(active, 0)
    parts.append(f"{active} {int(round(active_sum)):,}".replace(',', ' '))
    others = sorted(
        [(k, v) for k, v in dbm.items() if k != active],
        key=lambda x: -x[1]
    )
    for mgr, amount in others:
        parts.append(f"{mgr} {int(round(amount)):,}".replace(',', ' '))
    return ' + '.join(parts)


'''

# Найти место для вставки — перед def get_companies_with_metki_df
anchor = 'def get_companies_with_metki_df('
if anchor in text:
    text = text.replace(anchor, helper_code + anchor, 1)
    print('OK: format_debt_authors добавлен')
else:
    print('!! Не найден якорь get_companies_with_metki_df')

# === 2. В get_companies_with_metki_df добавить поле author ===
old_block = """        rows.append({
            'company_code': m.get('company_code') or code,
            'company_name': m.get('company_name') or '',
            'oblast': m.get('oblast') or '',
            'raion': m.get('raion') or '',
            'manager': m.get('active_manager') or m.get('manager') or '',"""

new_block = """        rows.append({
            'company_code': m.get('company_code') or code,
            'company_name': m.get('company_name') or '',
            'oblast': m.get('oblast') or '',
            'raion': m.get('raion') or '',
            'manager': m.get('active_manager') or m.get('manager') or '',
            'debt_author': format_debt_authors(m),"""

if old_block in text:
    text = text.replace(old_block, new_block, 1)
    print('OK: debt_author добавлен в get_companies_with_metki_df')
else:
    print('!! Не найден блок rows.append в get_companies_with_metki_df')

# === 3. В get_debt_companies добавить поле author ===
old_block2 = """        rows.append({
            'company_code': m.get('company_code') or code,
            'company': m.get('company_name') or '',
            'manager': m.get('active_manager') or m.get('manager') or '',
            'total_debt': debt,
            'debt_days_max': m.get('debt_days_max', 0),
        })"""

new_block2 = """        rows.append({
            'company_code': m.get('company_code') or code,
            'company': m.get('company_name') or '',
            'manager': m.get('active_manager') or m.get('manager') or '',
            'debt_author': format_debt_authors(m),
            'total_debt': debt,
            'debt_days_max': m.get('debt_days_max', 0),
        })"""

if old_block2 in text:
    text = text.replace(old_block2, new_block2, 1)
    print('OK: debt_author добавлен в get_debt_companies')
else:
    print('!! Не найден блок rows.append в get_debt_companies')

with open('data_loader.py', 'w', encoding='utf-8') as f:
    f.write(text)

print()
print('=== ГОТОВО ===')