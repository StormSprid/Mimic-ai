import chromadb
from sentence_transformers import SentenceTransformer
from tools.file.file_utils import get_file_for_read, get_names_in_chat
from tools.parser.cleaner import make_table, prepare_finetune_data, prepare_finetune_data_v2
import pandas as pd

# 1. Инициализируем базу и модель
client = chromadb.PersistentClient(path="./mimic_db")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
collection = client.get_or_create_collection(name="my_messages")

def add_to_rag(dataset):
    # Добавляем твои пары в базу
    for i, entry in enumerate(dataset):
        context = entry['messages'][0]['content'] # Что написали тебе
        response = entry['messages'][1]['content'] # Твой ответ

        if not context.strip() or context == "nan":
            continue
        
        # Генерируем вектор для контекста
        vector = model.encode(context).tolist()
        
        collection.add(
            ids=[str(i)],
            embeddings=[vector],
            documents=[context],
            metadatas=[{"response": response}]
        )

def ask_mimic(query):
    # Ищем похожий случай в истории
    print(f"DEBUG: В базе сейчас {collection.count()} записей")
    query_vector = model.encode(query).tolist()
    results = collection.query(query_embeddings=[query_vector], n_results=1)
    
    if results['metadatas'][0]:
        return results['metadatas'][0][0]['response']
    return "Хм, не помню, чтобы я такое обсуждал..."


def start_chat_loop():
    print("\n" + "="*30)
    print("🤖 MIMIC-AI: DIGITAL TWIN SYSTEM")
    print("Статус: База знаний загружена.")
    print("Введите 'exit', 'quit' или 'выход' для завершения.")
    print("="*30 + "\n")

    while True:
        # Получаем ввод от пользователя
        query = input("👤 Вы: ").strip()

        # Проверка на выход из цикла
        if query.lower() in ['exit', 'quit', 'выход', 'stop']:
            print("\n👋 До связи, Эмиль! Система отключается.")
            break

        if not query:
            continue

        # Получаем ответ из RAG-системы
        print("🔍 Поиск в памяти...")
        response = ask_mimic(query)

        # Выводим ответ твоего "двойника"
        print(f"🧬 Overrratted: {response}\n")

if __name__ == "__main__":
    # 1. Проверяем базу
    try:
        client.delete_collection(name="my_messages")
        print("🧹 Старая коллекция удалена.")
    except Exception:
        print("ℹ️ Коллекция еще не была создана, пропускаем удаление.")
    collection = client.get_or_create_collection(name="my_messages")
    get_names_in_chat(get_file_for_read("result.json"))
    current_count = collection.count()
    print(f"Текущее количество записей в базе: {current_count}")

    if current_count == 0:
        print("⚠️ База пуста! Начинаю загрузку...")
        df = make_table('result.json')
        
        # ВНИМАНИЕ: Проверь этот ник после запуска "сканера" выше!
        my_nickname = "Overrrated" 
        dataset = prepare_finetune_data_v2(df, my_nickname=my_nickname)
        
        if not dataset:
            print(f"❌ ОШИБКА: Датасет пуст. Возможно, ник '{my_nickname}' не найден в файле.")
        else:
            add_to_rag(dataset)
            print(f"✅ Готово! Теперь в базе {collection.count()} записей.")
    
    # 2. Запуск чата
    if collection.count() > 0:
        start_chat_loop()
    else:
        print("⛔ Чат не запущен, так как база пуста.")