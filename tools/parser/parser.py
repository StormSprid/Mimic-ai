import json

from tools.file.file_utils import get_file_for_read, parse_messages_from_data, print_msg_stat

def get_groupchat_stat(fileName):
    data = get_file_for_read(fileName)
    messages = parse_messages_from_data(data)
    members = messages[0]['members']
    
    stat = {}
    for usr in members:
        counter = 0
        for msg in messages:
            user_name = msg.get('from')
            if user_name == usr:
                counter+=1
        stat[usr] = counter
    
    print_msg_stat(stat)

def get_personal_stat(file_name):

    target_names = ["Лана Дель Рей", "Overrrated"]
    
    stat = {name: 0 for name in target_names}
    
    data = get_file_for_read(file_name)
    messages = parse_messages_from_data(data)
        
    for msg in messages:
        user_name = msg.get('from')
        if user_name in stat:
            stat[user_name] += 1
    
    print_msg_stat(stat)
    
    return stat





if __name__ == "__main__":
    get_groupchat_stat('result.json')
    get_personal_stat('lana.json')