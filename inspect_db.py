import chromadb

# Укажи путь к твоей базе, который ты использовал в rag_init
client = chromadb.PersistentClient(path="./mimic_db")

# Получаем коллекцию (убедись, что имя совпадает с тем, что в коде)
collection = client.get_collection(name="my_messages")

# Извлекаем данные (documents - тексты, metadatas - твои ответы)
data = collection.get(include=["documents", "metadatas"])

print(f"Всего записей в базе: {len(data['ids'])}")

# Выводим первые 5 записей для проверки
for i in range(min(5, len(data['ids']))):
    print(f"\nID: {data['ids'][i]}")
    print(f"Контекст (Document): {data['documents'][i]}")
    print(f"Твой ответ (Metadata): {data['metadatas'][i]['response']}")