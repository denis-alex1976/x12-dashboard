import shutil
from datetime import datetime

ts = datetime.now().strftime('%Y%m%d_%H%M%S')

for fname in ['data_loader.py']:
    bak = f'{fname}.bak_{ts}'
    shutil.copy(fname, bak)
    print(f'Бэкап: {bak}')

with open('data_loader.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

old_block = """        # Привязка — к АКТИВНОМУ менеджеру предприятия
        target_mgr = active_mgr if active_mgr else row_manager"""

new_block = """        # Привязка — к менеджеру КОНКРЕТНОЙ строки.
        # active_mgr — только fallback, если в строке нет менеджера.
        target_mgr = row_manager if row_manager and row_manager != '—' else active_mgr"""

found = False
for i, line in enumerate(lines):
    if "target_mgr = active_mgr if active_mgr else row_manager" in line:
        print(f'Найдено в строке {i+1}')
        print(f'  Было: {line.rstrip()}')

        # Заменяем блок (может быть 2 строки — комментарий + код)
        if i > 0 and "# Привязка — к АКТИВНОМУ менеджеру предприятия" in lines[i-1]:
            lines[i-1] = "        # Привязка — к менеджеру КОНКРЕТНОЙ строки.\n"
            lines[i] = "        # active_mgr — только fallback, если в строке нет менеджера.\n"
            lines.insert(i+1, "        target_mgr = row_manager if row_manager and row_manager != '—' else active_mgr\n")
        else:
            lines[i] = "        target_mgr = row_manager if row_manager and row_manager != '—' else active_mgr\n"

        found = True
        break

if not found:
    print('!! НЕ НАЙДЕНО. Проверь вручную.')
else:
    with open('data_loader.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print('OK: data_loader.py обновлён')

print('=== ГОТОВО ===')