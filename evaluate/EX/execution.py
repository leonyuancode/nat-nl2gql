import json
from nebula3.gclient.net import ConnectionPool
from nebula3.Config import Config
import pandas as pd
from nebula_tool import *
from util import write_json_file, read_json_data


def connect_nebula():
    config = Config()
    config.max_connection_pool_size = 20
    connection_pool = ConnectionPool()
    assert connection_pool.init([('49.52.27.111', 9669)], config)
    client = connection_pool.get_session('root', 'nebula')
    return client, connection_pool


def response2map(response):
    mapping = dict()
    for key in response.keys():
        values = response.column_values(key)
        try:
            values = json.loads(values.__repr__())
        except:
            values = [str(value.__repr__()) for value in values]
        mapping[key] = values
    return mapping


def check_json(dct):
    try:
        json.dumps(dct)
    except Exception as e:
        return False
    return True


def read_json(path):
    with open(path, "r", encoding="utf8") as f:
        dataset = json.load(f)
    return dataset


def get_execution_error(predict_file):
    datasets = read_json(predict_file)
    examples = []
    i = 1
    for data in datasets:
        print(i)
        data = json.loads(data)
        cypher = data["predict"]
        try:
            flag, res = execute_cypher_error(cypher)
            if not flag or res is None or len(res)==0:
                temp = {
                    'Qid': str(i),
                    'GQL': cypher,
                    "Error": str(res)
                }
                examples.append(temp)
        except Exception as e:
            pass
        i += 1

    # # client.release()
    # # connection_pool.close()
    with open("./EX_results/" + "error.json", "w", encoding="utf8") as f:
        json.dump(examples, f, ensure_ascii=False, indent=2)


def execution_file(predict_file, output_path):
    # client, connection_pool = connect_nebula()
    examples = []
    # datasets = read_json_data(predict_file)
    datasets = read_json(predict_file)
    i = 1
    for data in datasets:
        print(i)
        data = json.loads(data)
        cypher = data["predict"]
        # url = f"use {which_database};" + cypher
        answer = {}
        try:
            # resp = client.execute(url)
            # answer = response2map(resp)
            res = execute_cypher(cypher)
            if res is not None:
                answer = res
        except Exception as e:
            pass
        temp = {
            'Qid': str(i),
            'Answer': answer
        }
        i += 1
        if not check_json(temp):
            temp["Answer"] = {}
        examples.append(temp)
    # client.release()
    # connection_pool.close()
    with open("./EX_results/" + output_path, "w", encoding="utf8") as f:
        json.dump(examples, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    # file_path = '../mt5_predict.json'
    # out_path = '../mt5_predict_execute.json'
    # execution_file(file_path)

    # err = []
    # empty = []
    # not_empty = []
    # for file in ["./paper_data_ans.json"]:
    #     with open(file, "r", encoding="utf8") as f:
    #         examples = json.load(f)
    #         for example in examples:
    #             if not example['ans']:
    #                 err += [example]
    #             elif len(example['ans'][list(example['ans'].keys())[0]]) == 0:
    #                 empty += [example]
    #             else:
    #                 not_empty += [example]
    # print(len(err), len(empty), len(not_empty))
    # with open("./paper_data_err.json", "w", encoding="utf8") as f:
    #     json.dump(err, f, ensure_ascii=False, indent=2)
    # with open("./paper_data_empty.json", "w", encoding="utf8") as f:
    #     json.dump(empty, f, ensure_ascii=False, indent=2)
    # with open("./paper_data_valid.json", "w", encoding="utf8") as f:
    #     json.dump(not_empty, f, ensure_ascii=False, indent=2)

    client, connection_pool = connect_nebula()
    url = 'use stockKGQA; MATCH (s:stock) RETURN s.stock.name LIMIT 100'
    resp = client.execute(url)
    entity_list = list(response2map(resp).values())[0][6:16]
    print(entity_list)

    url = 'use stockKGQA; MATCH (t:trade) RETURN t.trade.name LIMIT 100'
    resp = client.execute(url)
    trade_list = list(response2map(resp).values())[0][6:16]
    print(trade_list)

    url = 'use stockKGQA; MATCH (p:public_offering_fund) RETURN p.public_offering_fund.name LIMIT 100'
    resp = client.execute(url)
    trade_list = list(response2map(resp).values())[0][0:10]
    print(trade_list)

    url = 'use stockKGQA; SHOW TAGS'
    resp = client.execute(url)
    trade_list = list(response2map(resp).values())[0][0:10]
    print(trade_list)

    client.release()
    connection_pool.close()

    path = 'C:/Users/Coco Tan/Desktop/llm微调测试.xlsx'
    df = pd.read_excel(path, sheet_name='1204')
    questions = df['query'].to_list()
    with open("../output.txt", "a", encoding="utf-8") as file:
        for item in questions:
            file.write(item + "\n")
