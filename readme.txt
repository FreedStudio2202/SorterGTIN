# Один файл
python clean_csv.py to_print2.csv

# С указанием имени результата
python clean_csv.py to_print2.csv -o cleaned.csv

# Несколько файлов сразу
python clean_csv.py file1.csv file2.csv file3.csv

# Если разделитель не | (например ;)
python clean_csv.py data.csv --sep ";"
