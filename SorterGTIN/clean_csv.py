#!/usr/bin/env python3
"""
clean_csv.py — очистка CSV с товарными данными

Что делает:
  1. Читает CSV (разделитель | по умолчанию)
  2. Извлекает из столбца Name:
       - размер  → Size
       - цвет    → Сolor
       - т.м.    → TM
  3. Убирает из Name: т.м., арт., размер, цвет, составы и материалы
  4. Сохраняет очищенный файл

Использование:
  python clean_csv.py input.csv
  python clean_csv.py input.csv -o result.csv
  python clean_csv.py input.csv --sep ";"
  python clean_csv.py *.csv          # несколько файлов сразу

Требования: Python 3.7+, pandas
  pip install pandas
"""

import argparse
import re
import sys
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    print("Ошибка: нужен pandas. Установите:  pip install pandas")
    sys.exit(1)


def parse_name(name: str):
    """Извлекает size, color, tm и возвращает очищенное название."""
    if not isinstance(name, str) or not name.strip():
        return "", "", "", ""

    size = ""
    color = ""
    tm = ""

    # --- Торговая марка ---
    m = re.search(r"т\.м\.\s*([^,]+)", name, re.IGNORECASE)
    if m:
        tm = m.group(1).strip()
        name = re.sub(r",\s*т\.м\.\s*[^,]+", "", name, flags=re.IGNORECASE)

    # --- Артикул ---
    name = re.sub(r",\s*арт\.\s*[^,]+", "", name, flags=re.IGNORECASE)

    # --- Размер ---
    m = re.search(r"размер\s*([^,]+)", name, re.IGNORECASE)
    if m:
        size = m.group(1).strip()
        name = re.sub(r",\s*размер\s*[^,]+", "", name, flags=re.IGNORECASE)

    # --- Цвет ---
    m = re.search(r"цвет\s*([^,]+)", name, re.IGNORECASE)
    if m:
        color = m.group(1).strip()
        name = re.sub(r",\s*цвет\s*[^,]+", "", name, flags=re.IGNORECASE)

    # --- Материалы / составы ---
    material_patterns = [
        r",?\s*внешний материал:.*$",
        r",?\s*внешняя ткань:.*$",
        r",?\s*подкладка:.*$",
        r",?\s*ладонь:.*$",
        r",?\s*наполнитель:.*$",
        r",?\s*материал верха:.*$",
        r",?\s*материла подкладки:.*$",
        r",?\s*материал подкладки:.*$",
        r",?\s*материал низа:.*$",
        r",?\s*подошва:.*$",
        r",?\s*контрастная ткань:.*$",
        r",?\s*сетка:.*$",
        r",\s*\d+[.,]?\d*\s*%\s*[^,]+(?:,\s*\d+[.,]?\d*\s*%\s*[^,]+)*",
        r",\s*\d+[.,]?\d*\s*%\s*[^,]+",
        r",\s*полиуретан,?\s*лайкра",
        r",\s*100%\s*полиэстер",
        r",\s*пластик",
        r",\s*без подкладки,?\s*не утепленная",
        r",\s*\d+\s*,\s*\d+.*$",  # остатки вида ", 73, 26"
    ]
    for pat in material_patterns:
        name = re.sub(pat, "", name, flags=re.IGNORECASE)

    # Финальная зачистка процентов и тканей
    name = re.sub(r",\s*\d+[.,]?\d*\s*%.*$", "", name)
    name = re.sub(
        r",\s*(нейлон|полиэстер|эластан|полиуретан|лайкра|полиамид|"
        r"хлопок|вискоза|спандекс).*$",
        "",
        name,
        flags=re.IGNORECASE,
    )

    # Прибираем пробелы и запятые
    name = re.sub(r"^,\s*", "", name)
    name = re.sub(r",\s*$", "", name)
    name = re.sub(r"\s*,\s*", ", ", name)
    name = re.sub(r"\s+", " ", name).strip()

    return name, size, color, tm


def clean_file(input_path: Path, output_path: Path = None, sep: str = "|") -> Path:
    """Читает, очищает и сохраняет CSV. Возвращает путь к результату."""
    df = pd.read_csv(input_path, sep=sep, dtype=str)

    # Убираем случайные строки-заголовки, если файл был склеен
    if "GTIN" in df.columns:
        df = df[df["GTIN"] != "GTIN"]
    if "Name" in df.columns:
        df = df[df["Name"].notna() & (df["Name"] != "Name")]
    df = df.reset_index(drop=True)

    if "Name" not in df.columns:
        raise ValueError(f"В файле {input_path.name} нет столбца Name")

    # Парсим
    parsed = df["Name"].apply(parse_name)
    df["Name"] = parsed.apply(lambda x: x[0])
    df["Size"] = parsed.apply(lambda x: x[1])
    df["Сolor"] = parsed.apply(lambda x: x[2])
    df["TM"] = parsed.apply(lambda x: x[3])

    # Порядок столбцов (если они есть)
    preferred = [
        "GTIN", "Serial", "Parity", "Cryptotail", "Name", "Code",
        "Size", "PrintName", "Manufacturer", "Сolor", "TM", "beforeDate",
    ]
    cols = [c for c in preferred if c in df.columns]
    # Добавляем остальные столбцы, если вдруг появились
    cols += [c for c in df.columns if c not in cols]
    df = df[cols].fillna("")

    # Путь сохранения
    if output_path is None:
        output_path = input_path.with_name(input_path.stem + "_cleaned.csv")

    df.to_csv(output_path, sep=sep, index=False)

    # Краткая статистика
    print(f"✓ {input_path.name}")
    print(f"  строк:           {len(df)}")
    print(f"  уникальных Name: {df['Name'].nunique()}")
    print(f"  Size заполнен:   {(df['Size'] != '').sum()}")
    print(f"  Color заполнен:  {(df['Сolor'] != '').sum()}")
    print(f"  TM заполнен:     {(df['TM'] != '').sum()}")
    print(f"  сохранено →      {output_path}")
    print()
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Очистка CSV: извлекает размер/цвет/ТМ из Name и сокращает названия"
    )
    parser.add_argument(
        "files",
        nargs="+",
        help="Входные CSV-файлы (можно несколько или *.csv)",
    )
    parser.add_argument(
        "-o", "--output",
        help="Имя выходного файла (только если один входной файл)",
    )
    parser.add_argument(
        "--sep",
        default="|",
        help="Разделитель столбцов (по умолчанию |)",
    )
    args = parser.parse_args()

    files = [Path(f) for f in args.files]
    for f in files:
        if not f.exists():
            print(f"Файл не найден: {f}", file=sys.stderr)
            sys.exit(1)

    if args.output and len(files) > 1:
        print("Ошибка: -o/--output можно указывать только при одном входном файле",
              file=sys.stderr)
        sys.exit(1)

    for f in files:
        out = Path(args.output) if args.output else None
        try:
            clean_file(f, out, sep=args.sep)
        except Exception as e:
            print(f"Ошибка при обработке {f.name}: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
