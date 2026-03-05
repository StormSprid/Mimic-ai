import json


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