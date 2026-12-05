import shutil
import re
from datetime import datetime

ts = datetime.now().strftime('%Y%m%d_%H%M%S')
bak = f'data_loader.py.bak_{ts}'
shutil.copy('data_loader.py', bak)
print(f'Бэкап: {bak}')

with open('data_loader.py', 'r', encoding='utf-8') as f:
    text = f.read()

# === ПРАВИЛЬНЫЕ ТЕЛА ===

correct_get_admin = '''def get_admin_settings():
    """
    Читает admin_settings из BonusSettings (строка 'admin_settings').
    Кэшируется на 5 минут.
    """
    global _admin_settings_cache
    now = datetime.now()

    if (_admin_settings_cache['data'] is not None and
            _admin_settings_cache['time'] is not None and
            (now - _admin_settings_cache['time']).total_seconds() < ADMIN_SETTINGS_TTL):
        return _admin_settings_cache['data']

    try:
        worksheet = _get_worksheet(GSHEETS_BONUS_WORKSHEET)
        data = worksheet.get_all_values()
        if not data or len(data) < 2:
            return dict(DEFAULT_ADMIN_SETTINGS)

        for row in data[1:]:
            if len(row) >= 2 and row[0].strip() == 'admin_settings':
                try:
                    settings = json.loads(row[1])
                    result = dict(DEFAULT_ADMIN_SETTINGS)
                    result.update(settings)
                    _admin_settings_cache['data'] = result
                    _admin_settings_cache['time'] = now
                    return result
                except json.JSONDecodeError:
                    print("Не удалось распарсить admin_settings")
                    return dict(DEFAULT_ADMIN_SETTINGS)

        default = dict(DEFAULT_ADMIN_SETTINGS)
        _admin_settings_cache['data'] = default
        _admin_settings_cache['time'] = now
        return default
    except Exception as e:
        print(f"Ошибка чтения admin_settings: {e}")
        if _admin_settings_cache['data'] is not None:
            return _admin_settings_cache['data']
        return dict(DEFAULT_ADMIN_SETTINGS)
'''

correct_get_bonus = '''def get_bonus_settings():
    """
    Читает настройки бонусов из BonusSettings (строка 'settings').
    Кэшируется на 5 минут.
    """
    global _bonus_cache
    now = datetime.now()

    if (_bonus_cache['data'] is not None and
            _bonus_cache['time'] is not None and
            (now - _bonus_cache['time']).total_seconds() < BONUS_TTL):
        return _bonus_cache['data']

    try:
        worksheet = _get_worksheet(GSHEETS_BONUS_WORKSHEET)
        data = worksheet.get_all_values()
        if not data or len(data) < 2:
            return dict(DEFAULT_BONUS_SETTINGS)

        for row in data[1:]:
            if len(row) >= 2 and row[0].strip() == 'settings':
                try:
                    settings = json.loads(row[1])
                    result = dict(DEFAULT_BONUS_SETTINGS)
                    result.update(settings)
                    _bonus_cache['data'] = result
                    _bonus_cache['time'] = now
                    return result
                except json.JSONDecodeError:
                    print("Не удалось распарсить JSON настроек бонусов")
                    return dict(DEFAULT_BONUS_SETTINGS)

        default = dict(DEFAULT_BONUS_SETTINGS)
        _bonus_cache['data'] = default
        _bonus_cache['time'] = now
        return default
    except Exception as e:
        print(f"Ошибка чтения BonusSettings: {e}")
        if _bonus_cache['data'] is not None:
            return _bonus_cache['data']
        return dict(DEFAULT_BONUS_SETTINGS)
'''

# === УНИВЕРСАЛЬНАЯ ЗАМЕНА ===
# Ищем "def ИМЯ(" и заменяем тело до следующего "def " на уровне модуля (без отступа).

def replace_function(text, func_name, new_body):
    # Паттерн: начало функции
    pattern = re.compile(
        r'(^def ' + re.escape(func_name) + r'\(.*?\n)'  # заголовок + \n
        r'(.*?)'                                          # тело (нежадно)
        r'(?=\n^def |\n^class |\Z)',                      # до след. def/class или конца
        re.MULTILINE | re.DOTALL
    )
    match = pattern.search(text)
    if not match:
        print(f'!! Функция {func_name} НЕ НАЙДЕНА')
        return text, False
    # new_body — это "def ИМЯ(...):\n    ..." целиком
    # Убираем из new_body первую строку (def...), оставляем тело
    lines = new_body.split('\n', 1)
    body_only = lines[1] if len(lines) > 1 else ''
    # Собираем: заголовок (оригинальный) + новое тело
    result = text[:match.start()] + match.group(1) + body_only + text[match.end():]
    return result, True

text, ok1 = replace_function(text, 'get_admin_settings', correct_get_admin)
if ok1:
    print('OK: get_admin_settings — заменена')

text, ok2 = replace_function(text, 'get_bonus_settings', correct_get_bonus)
if ok2:
    print('OK: get_bonus_settings — заменена')

with open('data_loader.py', 'w', encoding='utf-8') as f:
    f.write(text)

print()
print('=== ГОТОВО ===')