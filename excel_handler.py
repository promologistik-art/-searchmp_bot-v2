import io
import pandas as pd
from typing import List, Dict


def create_excel_report(results: List[Dict]) -> io.BytesIO:
    """Создает Excel отчет с результатами анализа"""
    if not results:
        df = pd.DataFrame([{'Статус': 'Нет данных'}])
    else:
        df = pd.DataFrame(results)

        df = df.rename(columns={
            'category': 'Категория',
            'name': 'Название товара',
            'price': 'Цена (руб)',
            'revenue': 'Выручка за 30 дней',
            'competitors': 'Количество конкурентов',
            'brand': 'Бренд',
            'seller': 'Продавец',
        })

        if 'url' in df.columns:
            df['Ссылка на Ozon'] = df['url']
            df = df.drop(columns=['url'])

        if 'Выручка за 30 дней' in df.columns:
            df['Выручка за 30 дней'] = df['Выручка за 30 дней'].apply(
                lambda x: f"{x:,.0f}".replace(',', ' ')
            )

    out = io.BytesIO()
    with pd.ExcelWriter(out, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Результаты анализа')

        worksheet = writer.sheets['Результаты анализа']

        column_widths = {
            'A': 15,
            'B': 50,
            'C': 12,
            'D': 20,
            'E': 18,
            'F': 20,
            'G': 25,
            'H': 50,
        }

        for col, width in column_widths.items():
            if col in worksheet.column_dimensions:
                worksheet.column_dimensions[col].width = width

    out.seek(0)
    return out


def create_category_template(categories):
    """Создает Excel шаблон со ВСЕМИ категориями"""
    if not categories:
        return None

    data = []
    for i, cat in enumerate(categories, 1):
        path = cat.get('path', '')
        name = cat.get('name', '')

        # Разделяем путь на основную категорию и подкатегории
        path_parts = path.split('/') if path else []

        main_category = path_parts[0] if len(path_parts) > 0 else name
        subcategory = '/'.join(path_parts[1:]) if len(path_parts) > 1 else ''

        data.append({
            '№': i,
            'Категория': name,
            'Основная категория': main_category,
            'Подкатегория': subcategory,
            'Полный путь': path,
            'Выбрать': 'НЕТ'
        })

    df = pd.DataFrame(data)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Категории')

        worksheet = writer.sheets['Категории']
        worksheet.column_dimensions['A'].width = 8  # №
        worksheet.column_dimensions['B'].width = 50  # Категория
        worksheet.column_dimensions['C'].width = 30  # Основная категория
        worksheet.column_dimensions['D'].width = 50  # Подкатегория
        worksheet.column_dimensions['E'].width = 80  # Полный путь
        worksheet.column_dimensions['F'].width = 10  # Выбрать

        worksheet['G1'] = '📌 ИНСТРУКЦИЯ:'
        worksheet['G2'] = '1. Всего категорий: ' + str(len(categories))
        worksheet['G3'] = '2. Поставьте "ДА" в колонке "Выбрать" для нужных категорий'
        worksheet['G4'] = '3. Можно фильтровать по основной категории'
        worksheet['G5'] = '4. Сохраните файл и загрузите обратно'

    output.seek(0)
    return output


def parse_categories_from_excel(file_bytes, apply_exclusions=False):
    """Парсит загруженный Excel файл и возвращает список выбранных категорий
    apply_exclusions - если True, применяет список исключений (для интерфейса)
    """
    try:
        df = pd.read_excel(io.BytesIO(file_bytes))

        # Проверяем наличие нужных колонок
        if 'Полный путь' not in df.columns:
            if 'Категория' not in df.columns or 'Путь' not in df.columns:
                return None

        selected = []

        # Ищем колонку 'Выбрать'
        choose_column = None
        for col in df.columns:
            if col.lower() == 'выбрать':
                choose_column = col
                break

        if choose_column:
            for _, row in df.iterrows():
                choose_value = str(row.get(choose_column, '')).upper().strip()
                if choose_value in ['ДА', 'YES', '1', 'TRUE', 'ДА']:
                    # Определяем, откуда брать путь
                    if 'Полный путь' in df.columns:
                        path = row['Полный путь']
                        name = path.split('/')[-1] if path else ''
                    else:
                        name = row['Категория']
                        path = row['Путь']

                    # Применяем исключения только если apply_exclusions=True
                    if apply_exclusions:
                        from categories import is_allowed_category
                        if not is_allowed_category(name, path):
                            continue

                    selected.append({
                        'name': name,
                        'path': path,
                        'user_defined': True
                    })
        else:
            # Если нет колонки выбора, берем все строки
            for _, row in df.iterrows():
                if 'Полный путь' in df.columns:
                    path = row['Полный путь']
                    name = path.split('/')[-1] if path else ''
                else:
                    name = row['Категория']
                    path = row['Путь']

                # Применяем исключения только если apply_exclusions=True
                if apply_exclusions:
                    from categories import is_allowed_category
                    if not is_allowed_category(name, path):
                        continue

                selected.append({
                    'name': name,
                    'path': path,
                    'user_defined': True
                })

        return selected

    except Exception as e:
        print(f"Ошибка парсинга Excel: {e}")
        return None