from tools.file.file_utils import get_file_for_read, parse_messages_from_data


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
    

