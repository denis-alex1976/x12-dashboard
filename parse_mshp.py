"""
Парсинг сельхозпредприятий с mshp.gov.by.
Универсальный парсер таблиц по заголовкам.
Результат: enterprises_raw.jsonl
"""
import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin

MSP_URL = "https://mshp.gov.by/ru/sh-ru/"
OUTPUT_FILE = "enterprises_raw.jsonl"
DELAY = 1.0  # секунда между запросами


def get_raion_links():
    """Собирает все ссылки на районы со страницы mshp.gov.by/ru/sh-ru/."""
    print(f"Загрузка {MSP_URL}...")
    try:
        r = requests.get(MSP_URL, timeout=30, headers={'User-Agent': 'Mozilla/5.0'})
        r.encoding = 'utf-8'
        r.raise_for_status()
    except Exception as e:
        print(f"ОШИБКА: {e}")
        return []

    soup = BeautifulSoup(r.text, 'html.parser')

    links = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        # Ищем ссылки на районные сайты
        if 'region.gov.by' in href:
            text = a.get_text(strip=True)
            if text and len(text) > 3:
                links.append((text, href))

    print(f"Найдено ссылок на районы: {len(links)}")
    return links


def parse_raion_page(url, raion_name):
    """Парсит страницу района. Ищет таблицу с предприятиями."""
    try:
        r = requests.get(url, timeout=30, headers={'User-Agent': 'Mozilla/5.0'})
        r.encoding = 'utf-8'
        r.raise_for_status()
    except Exception as e:
        print(f"  ОШИБКА загрузки {url}: {e}")
        return []

    soup = BeautifulSoup(r.text, 'html.parser')

    enterprises = []

    # Ищем все таблицы на странице
    for table in soup.find_all('table'):
        # Проверяем заголовки
        headers = []
        header_row = table.find('tr')
        if header_row:
            for th in header_row.find_all(['th', 'td']):
                headers.append(th.get_text(strip=True).lower())

        # Ищем по ключевым словам
        has_name = any('наимен' in h or 'назван' in h for h in headers)
        has_director = any('руковод' in h or 'директор' in h or 'фио' in h for h in headers)
        has_address = any('адрес' in h or 'почт' in h for h in headers)

        if not (has_name or has_director or has_address):
            continue

        # Парсим строки
        rows = table.find_all('tr')[1:]  # пропускаем шапку
        for row in rows:
            cells = row.find_all(['td', 'th'])
            if len(cells) < 2:
                continue

            # Извлекаем данные
            values = [c.get_text(strip=True) for c in cells]

            # Пытаемся сопоставить с заголовками
            enterprise = {
                'raion': raion_name,
                'name': '',
                'director': '',
                'email': '',
                'address': '',
                'phone': '',
                'raw': values,
            }

            for i, h in enumerate(headers):
                if i >= len(values):
                    break
                v = values[i]
                if not v:
                    continue

                if 'наимен' in h or 'назван' in h:
                    enterprise['name'] = v
                elif 'руковод' in h or 'директор' in h or 'фио' in h:
                    enterprise['director'] = v
                elif 'email' in h or 'электрон' in h or 'сайт' in h:
                    enterprise['email'] = v
                elif 'адрес' in h or 'почт' in h:
                    enterprise['address'] = v
                elif 'телефон' in h or 'тел' in h:
                    enterprise['phone'] = v

            # Если имя не нашли — берём вторую ячейку (первая — номер)
            if not enterprise['name'] and len(values) > 1:
                # Пропускаем номер
                if values[0].isdigit():
                    enterprise['name'] = values[1]

            # Сохраняем, если есть хоть что-то
            if enterprise['name']:
                enterprises.append(enterprise)

    return enterprises


def main():
    print("=" * 70)
    print("ПАРСИНГ ПРЕДПРИЯТИЙ С mshp.gov.by")
    print("=" * 70)

    links = get_raion_links()
    if not links:
        print("Не удалось получить ссылки на районы")
        return

    all_enterprises = []

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for i, (raion_name, url) in enumerate(links, 1):
            print(f"\n[{i}/{len(links)}] {raion_name}")
            print(f"  URL: {url}")

            enterprises = parse_raion_page(url, raion_name)
            print(f"  Найдено: {len(enterprises)}")

            for e in enterprises:
                f.write(json.dumps(e, ensure_ascii=False) + '\n')
                all_enterprises.append(e)

            time.sleep(DELAY)

    print()
    print("=" * 70)
    print(f"ГОТОВО! Всего предприятий: {len(all_enterprises)}")
    print(f"Файл: {OUTPUT_FILE}")
    print("=" * 70)


if __name__ == "__main__":
    main()