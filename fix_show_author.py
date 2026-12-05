import shutil
from datetime import datetime

ts = datetime.now().strftime('%Y%m%d_%H%M%S')
bak = f'dashboard.py.bak_{ts}'
shutil.copy('dashboard.py', bak)
print(f'Бэкап: {bak}')

with open('dashboard.py', 'r', encoding='utf-8') as f:
    text = f.read()

changes = 0

# === ПРАВКА 1: «Все предприятия» — колонки ===
old1 = """                display = display[['company_code', 'company_name', 'oblast', 'raion', 'manager',
                                    'debt_amount', 'court_amount', 'overpay_amount',
                                    'status_display', 'metki']]
                display.columns = ['Код', 'Название', 'Область', 'Район', 'Менеджер',
                                    'Дебиторка, BYN', 'В суде, BYN', 'Переплата, BYN',
                                    'Статус', 'Метки']"""

new1 = """                display = display[['company_code', 'company_name', 'oblast', 'raion', 'manager',
                                    'debt_author',
                                    'debt_amount', 'court_amount', 'overpay_amount',
                                    'status_display', 'metki']]
                display.columns = ['Код', 'Название', 'Область', 'Район', 'Менеджер',
                                    'Автор долга',
                                    'Дебиторка, BYN', 'В суде, BYN', 'Переплата, BYN',
                                    'Статус', 'Метки']"""

if old1 in text:
    text = text.replace(old1, new1, 1)
    print('OK: Правка 1 (Все предприятия) — применена')
    changes += 1
else:
    print('!! Правка 1 (Все предприятия) — НЕ НАЙДЕНО')

# === ПРАВКА 2: Списки по категориям — Менеджер + Автор долга ===
old2 = """                        rows.append({
                            'Код': m.get('company_code') or code,
                            'Название': m.get('company_name', ''),
                            'Менеджер': m.get('manager', ''),
                            'Район': m.get('raion', ''),
                            'Дебиторка': format_int(m.get('debt_amount', 0)),"""

new2 = """                        rows.append({
                            'Код': m.get('company_code') or code,
                            'Название': m.get('company_name', ''),
                            'Менеджер': m.get('active_manager') or m.get('manager', ''),
                            'Автор долга': data_loader.format_debt_authors(m),
                            'Район': m.get('raion', ''),
                            'Дебиторка': format_int(m.get('debt_amount', 0)),"""

if old2 in text:
    text = text.replace(old2, new2, 1)
    print('OK: Правка 2 (Списки по категориям) — применена')
    changes += 1
else:
    print('!! Правка 2 (Списки по категориям) — НЕ НАЙДЕНО')

# === ПРАВКА 3: Превышение лимита ===
old3 = """                            rows.append({
                                'Код': m.get('company_code') or code,
                                'Название': m.get('company_name', ''),
                                'Менеджер': m.get('manager', ''),
                                'Район': m.get('raion', ''),
                                'Дебиторка': format_int(debt),
                                'Дней долга': m.get('debt_days_max', 0),
                                'Превышение': over_display,
                            })"""

new3 = """                            rows.append({
                                'Код': m.get('company_code') or code,
                                'Название': m.get('company_name', ''),
                                'Менеджер': m.get('active_manager') or m.get('manager', ''),
                                'Автор долга': data_loader.format_debt_authors(m),
                                'Район': m.get('raion', ''),
                                'Дебиторка': format_int(debt),
                                'Дней долга': m.get('debt_days_max', 0),
                                'Превышение': over_display,
                            })"""

if old3 in text:
    text = text.replace(old3, new3, 1)
    print('OK: Правка 3 (Превышение лимита) — применена')
    changes += 1
else:
    print('!! Правка 3 (Превышение лимита) — НЕ НАЙДЕНО')

# === ПРАВКА 4: Переплаты ===
old4 = """                        rows.append({
                            'Код': m.get('company_code') or code,
                            'Название': m.get('company_name', ''),
                            'Менеджер': m.get('manager', ''),
                            'Район': m.get('raion', ''),
                            'Переплата': format_int(m.get('overpay_amount', 0)),
                        })"""

new4 = """                        rows.append({
                            'Код': m.get('company_code') or code,
                            'Название': m.get('company_name', ''),
                            'Менеджер': m.get('active_manager') or m.get('manager', ''),
                            'Автор долга': data_loader.format_debt_authors(m),
                            'Район': m.get('raion', ''),
                            'Переплата': format_int(m.get('overpay_amount', 0)),
                        })"""

if old4 in text:
    text = text.replace(old4, new4, 1)
    print('OK: Правка 4 (Переплаты) — применена')
    changes += 1
else:
    print('!! Правка 4 (Переплаты) — НЕ НАЙДЕНО')

# === СОХРАНЕНИЕ ===
with open('dashboard.py', 'w', encoding='utf-8') as f:
    f.write(text)

print()
print(f'=== ГОТОВО: применено правок: {changes} из 4 ===')