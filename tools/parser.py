import json

def get_stat(fileName):
    with open('result.json','r',encoding='utf-8') as file:
        data = json.load(file)
        messages = data['messages']
        members = messages[0]['members']
        stat = {}
        for usr in members:
            counter = 0
            for msg in messages:
                user_name = msg.get('from')
                if user_name == usr:
                    counter+=1
            stat[usr] = counter
    
    print(stat)



if __name__ == "__main__":
    get_stat('result.json')