import json
import pandas as pd
from util import write_json_file, read_json_data
from neo4j_util import *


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


def execution_file(predict_file, output_path):
    # client, connection_pool = connect_nebula()
    examples = []
    # datasets = read_json_data(predict_file)
    datasets = read_json(predict_file)
    i = 1
    for data in datasets:
        print(i)
        # data = json.loads(data)
        cypher = data["predict"]
        answer = execute_cypher(cypher)
        temp = {
            'Qid': str(i),
            'answer': answer
        }
        i += 1
        if not check_json(temp):
            temp["answer"] = {}
        examples.append(temp)
    # client.release()
    # connection_pool.close()
    with open("./EX_results/" + output_path, "w", encoding="utf8") as f:
        json.dump(examples, f, ensure_ascii=False, indent=2)

def execution_file_2(predict_file, output_path):
    examples = []
    datasets = read_json(predict_file)
    i = 1
    for data in datasets:
        print(i)
        data = json.loads(data)
        cypher = data["predict"]
        answer = execute_cypher(cypher)
        temp = {
            'Qid': str(i),
            'answer': answer
        }
        i += 1
        if not check_json(temp):
            temp["answer"] = {}
        examples.append(temp)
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

    pass
