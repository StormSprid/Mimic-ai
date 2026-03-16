from tools.file.file_utils import get_file_for_read, parse_messages_from_data, write_in_file
import pandas as pd
import json
from datetime import date



def prepare_dataset(file_name, user_name = "Overrratted"):
    # 1. Прочитай JSON
    data = get_file_for_read(file_name)
    messages = parse_messages_from_data(data)
    
    # 2. Очисти от не-текстовых сообщений
    for i in range(10):
        print(f"{messages[i].get('from', 'Системное уведомление')} :  {messages[i]['text']}")
    # 3. Склей сообщения, идущие подряд от одного автора
    # 4. Сохрани в формате:
    # {"context": "Привет, как дела?", "response": "Привет! Да вот, учу Python для ИИ."}
    


def make_table(file_name):
    with open(file_name, 'r', encoding='utf-8') as f:
        data = json.load(f)

    df = pd.DataFrame(data['messages'])
    df = df[['from', 'text', 'date', 'type']]
    df = df[df['type'] == 'message']
    df = df.dropna(subset=['text', 'from'])

    def clean_text(text):
        if isinstance(text, list):
            return "".join([part if isinstance(part, str) else part.get('text', '') for part in text])
        return text

    df['text'] = df['text'].apply(clean_text)
    df = df[df['text'].str.strip() != ""] 
    
    return df

def get_user_data(df, nickname):
    user_df = df[df['from'] == nickname]
    
    count = len(user_df)
    
    messages_list = user_df['text'].tolist()
    
    return count, messages_list

# 3. Формируем структуру для Fine-tuning (формат "ChatML")
# Это стандарт, который понимают большинство современных моделей
def format_row(row):
    return {
        "messages": [
            {"role": "user", "content": row['context_text']},
            {"role": "assistant", "content": row['text']}
        ]
    }


def prepare_finetune_data(df, my_nickname="Overrrated"):
    # 1. Создаем колонки с предыдущим сообщением и его автором
    # shift(1) смещает данные на одну строку вниз
    df['context_text'] = df['text'].shift(1)
    df['context_from'] = df['from'].shift(1)
    
    # 2. Фильтруем данные:
    # - Сообщение должно быть от ТЕБЯ
    # - Предыдущее сообщение должно быть НЕ от ТЕБЯ (это ответ собеседнику)
    train_df = df[
        (df['from'] == my_nickname) & 
        (df['context_from'] != my_nickname) &
        (df['context_text'].notna())
    ].copy()



    # Применяем форматирование
    dataset = train_df.apply(format_row, axis=1).tolist()

    # 4. Сохраняем в файл .jsonl
    write_in_file(date.today()+'_dataset.jsonl',dataset)
            
    print(f"--- Подготовка завершена ---")
    print(f"Создано пар для обучения: {len(dataset)}")
    return dataset

def prepare_finetune_data_v2(df, my_nickname="Overrrated"):
    # Сначала склеиваем "лесенки"
    clean_df = group_messages(df)
    
    # Теперь ищем пары: чужой блок -> твой блок
    clean_df['context_text'] = clean_df['text'].shift(1)
    clean_df['context_from'] = clean_df['from'].shift(1)
    
    train_df = clean_df[
        (clean_df['from'] == my_nickname) & 
        (clean_df['context_from'] != my_nickname)
    ].copy()
    
    # Дальше твой стандартный format_row...
    return train_df.apply(format_row, axis=1).tolist()

def group_messages(df, time_threshold_sec=120):
    # 1. Считаем разницу во времени между текущим и предыдущим сообщением
    df['date'] = pd.to_datetime(df['date'])
    df['time_diff'] = df['date'].diff().dt.total_seconds().fillna(0)
    
    # 2. Определяем, является ли сообщение продолжением (тот же автор + мало времени)
    df['is_continuation'] = (
        (df['from'] == df['from'].shift(1)) & 
        (df['time_diff'] < time_threshold_sec)
    )
    
    # 3. Создаем уникальный ID для каждого блока связанных сообщений
    df['block_id'] = (~df['is_continuation']).cumsum()
    
    # 4. Группируем и склеиваем текст
    grouped_df = df.groupby(['block_id', 'from'], as_index=False).agg({
        'text': lambda x: " ".join(map(str, x)),
        'date': 'first'
    })

    write_in_file(f'{date.today()}_dataset.jsonl',grouped_df)
    
    return grouped_df
