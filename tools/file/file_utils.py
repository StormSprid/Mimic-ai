import json
import pandas as pd
import os

def get_file_for_read(file_name):
    try:
        with open(file_name,'r',encoding='utf-8') as file:
            return json.load(file)
    except Exception as err:
        raise RuntimeError(f"Error opening file {file_name}: {err}") from err
    
def print_msg_stat(stat):
    try:
        print("--- Message Statistic ---")
        for name, count in stat.items():
            print(f"{name}: {count}")
    except Exception as err:
        raise RuntimeError(f"Message Statistic Eror: {err}") from err
    
def parse_messages_from_data(data):
    try:
        return data['messages']
    except Exception as err:
        raise RuntimeError("parse_messages_from_data: {err} ") from err

def get_names_in_chat(data):
    df = pd.DataFrame(data['messages'])
    print("--- Список имен в твоем чате ---")
    print(df['from'].value_counts().head(10))

def write_in_file(file_name, dataset):
    """
    Записывает данные в файл. 
    Если в пути указана папка, она будет создана автоматически.
    """
    # 1. Если путь содержит папки (например, 'logs/2026-03-16_data.jsonl')
    folder = os.path.dirname(file_name)
    if folder:
        os.makedirs(folder, exist_ok=True) # Создаем только ПАПКУ

    # 2. Пишем сразу в ФАЙЛ
    try:
        with open(file_name, 'w', encoding='utf-8') as f:
            for entry in dataset:
                # Каждая запись — это строка в формате JSONL
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        print(f"✅ Файл успешно сохранен: {file_name}")
        return True
    except Exception as err:
        raise RuntimeError(f"Ошибка записи в файл {file_name}: {err}") from err
    
