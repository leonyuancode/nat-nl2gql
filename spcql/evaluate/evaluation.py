import json
from EM.evaluation_em import evaluate_em
from EX.evaluation_ex import evaluat_ex
from EX.execution import execution_file, execution_file_2
from util import write_json_file, read_json_data


def get_index_query_goldcypher_precypher(gold_path, pre_path):
    index_query_goldcypher_precyphers = []
    indexs = []
    with open(gold_path, 'r', encoding='utf-8') as file1:
        dicts1 = json.load(file1)
    with open(pre_path, 'r', encoding='utf-8') as file2:
        dicts2 = json.load(file2)
        pre_cyphers = list(dicts2.values())
    for dict1, dict2 in zip(dicts1, pre_cyphers):
        temp = {
            'qid': dict1['qid'],
            'query': dict1['q'],
            'goldcypher': dict1['a'],
            'pre_cypher': dict2,
        }
        index_query_goldcypher_precyphers.append(temp)
        indexs.append(dict1['qid'])
    with open('index_query_goldcypher_precyphers.json', 'w', encoding='utf-8') as json_file:
        json.dump(index_query_goldcypher_precyphers, json_file, indent=2, ensure_ascii=False)
    return index_query_goldcypher_precyphers, indexs


def read_gold_cyphers(gold_path):
    gold_cyphers = []
    with open(gold_path, 'r', encoding='utf-8') as file:
        dicts = json.load(file)
        for dict in dicts:
            gold_cyphers.append(dict['a'])
    return gold_cyphers


def read_predict_cyphers(pre_path):
    with open(pre_path, 'r', encoding='utf-8') as file:
        dicts = json.load(file)
        pre_cyphers = list(dicts.values())
    return pre_cyphers


def read_gold_cyphers_execute(pre_path_execute):
    gold_cyphers_execute = []
    with open(pre_path_execute, 'r', encoding='utf-8') as file:
        dicts = json.load(file)
        for dict in dicts:
            gold_cyphers_execute.append(dict['answer'])
    return gold_cyphers_execute


def read_predict_cyphers_execute(pre_path_execute):
    pre_cyphers_execute = []
    with open(pre_path_execute, 'r', encoding='utf-8') as file:
        dicts = json.load(file)
        for dict in dicts:
            pre_cyphers_execute.append(dict['answer'])
    return pre_cyphers_execute


def read_json(path):
    with open(path, "r", encoding="utf8") as f:
        dataset = json.load(f)
    return dataset


def read_gold_predict_cyphers_2(predict_path, labels: list):
    gold_cyphers = []
    pre_cypher = []
    datas = read_json(predict_path)
    labels_dict = read_json("../data/test.json")

    for i, data in enumerate(datas):
        data = json.loads(data)
        predict = data[labels[1]]
        pre_cypher.append(predict)

        label = labels_dict[i]["cypher"]
        gold_cyphers.append(label)

    return gold_cyphers, pre_cypher


def read_gold_predict_cyphers(predict_path, labels: list):
    gold_cyphers = []
    pre_cypher = []
    # datas = read_json(predict_path)
    datas = read_json_data(predict_path)
    labels_dict = read_json("../data/test.json")

    for i, data in enumerate(datas):
        # data = json.loads(data)
        predict = data[labels[1]]
        pre_cypher.append(predict)

        label = labels_dict[i]["cypher"]
        gold_cyphers.append(label)

    return gold_cyphers, pre_cypher


def evaluate_EM(file_path):
    gold_cyphers, pre_cyphers = read_gold_predict_cyphers(file_path, ["cypher", "predict"])
    count, acc = 0, 0
    res_em = []
    for idx, gold_cypher, pre_cypher in zip(range(len(gold_cyphers)), gold_cyphers, pre_cyphers):
        count += 1
        res = False
        try:
            res, _, _, _, _ = evaluate_em(gold_cypher, pre_cypher, escape_part=[], escape_section=[])
        except Exception as e:
            pass
        if res:
            acc += 1
        else:
            # print(idx)
            res_em.append({"Qid": idx + 1, "label": gold_cypher, "predict": pre_cypher})
    # write_json_file("./em_result.json", res_em)
    print(file_path + f' Accuracy of EM: {"{:.2%}".format(acc / count)}')


def evaluate_EM_2(file_path):
    gold_cyphers, pre_cyphers = read_gold_predict_cyphers_2(file_path, ["label", "predict"])
    count, acc = 0, 0
    res_em = []
    for idx, gold_cypher, pre_cypher in zip(range(len(gold_cyphers)), gold_cyphers, pre_cyphers):
        count += 1
        res = False
        try:
            res, _, _, _, _ = evaluate_em(gold_cypher, pre_cypher, escape_part=[], escape_section=[])
        except Exception as e:
            pass
        if res:
            acc += 1
        else:
            # print(idx)
            res_em.append({"Qid": idx + 1, "label": gold_cypher, "predict": pre_cypher})
    # write_json_file("./em_result.json", res_em)
    print(file_path + f' Accuracy of EM: {"{:.2%}".format(acc / count)}')


def evaluate_EX(file_path, output_path):
    # execution_file(file_path, output_path)  # 在nebula graph中执行
    gold_cyphers_execute = read_gold_cyphers_execute("../data/test.json")
    pre_cyphers_execute = read_predict_cyphers_execute("./EX_results/" + output_path)

    count, acc = 0, 0
    for gold_cypher, pre_cypher in zip(gold_cyphers_execute, pre_cyphers_execute):
        count += 1
        res = False
        try:
            res = evaluat_ex(gold_cypher, pre_cypher)
        except Exception as e:
            pass
        if res:
            acc += 1
    print(file_path + f'Accuracy of EX: {"{:.2%}".format(acc / count)}')


def evaluate_EX_2(file_path, output_path):
    # execution_file_2(file_path, output_path)  # 在nebula graph中执行
    gold_cyphers_execute = read_gold_cyphers_execute("../data/test.json")
    pre_cyphers_execute = read_predict_cyphers_execute("./EX_results/" + output_path)

    count, acc = 0, 0
    for gold_cypher, pre_cypher in zip(gold_cyphers_execute, pre_cyphers_execute):
        count += 1
        res = False
        try:
            res = evaluat_ex(gold_cypher, pre_cypher)
        except Exception as e:
            pass
        if res:
            acc += 1
    print(file_path + f'Accuracy of EX: {"{:.2%}".format(acc / count)}')

if __name__ == '__main__':
    # path = "../icl_predict/predict/qwen2.json"
    # evaluate_EM(path)
    # evaluate_EX(path, "qwen2.json")
    # path = "../icl_predict/predict/chatgpt_3.json"
    # evaluate_EM(path)
    # evaluate_EX(path, "chatgpt_3.json")
    # path = "../icl_predict/predict/chatgpt_4.json"
    # evaluate_EM(path)
    # evaluate_EX(path, "chatgpt_4.json")
    # path = "../icl_predict/predict/llama3.2.json"
    # evaluate_EM(path)
    # evaluate_EX(path, "llama3.2.json")

    # path = "../icl_predict/predict/llama3.1.json"
    # evaluate_EM(path)
    # evaluate_EX(path, "llama3.1.json")

    # path = "../LLaMA-Factory-main/saves/FinGQL/schema/qwen2.5_14b_instruct/lora/predict/generated_predictions.json"
    # evaluate_EM_2(path)
    # evaluate_EX_2(path, "schema.json")
    # path = "../LLaMA-Factory-main/saves/FinGQL/schema_chinese/qwen2.5_14b_instruct/lora/predict/generated_predictions.json"
    # evaluate_EM_2(path)
    # evaluate_EX_2(path, "schema_chinese.json")
    # path = "../LLaMA-Factory-main/saves/FinGQL/schema_relative/qwen2.5_14b_instruct/lora/predict/generated_predictions.json"
    # evaluate_EM_2(path)
    # evaluate_EX_2(path, "schema_relative.json")
    # path = "../LLaMA-Factory-main/saves/FinGQL/schema_relative_chinese/qwen2.5_14b_instruct/lora/predict/generated_predictions.json"
    # evaluate_EM_2(path)
    # evaluate_EX_2(path, "schema_relative_chinese.json")

    path = "../LLaMA-Factory-main/saves/FinGQL/schema/llama3.2_3b_instruct/lora/predict/generated_predictions.json"
    evaluate_EM_2(path)
    evaluate_EX_2(path, "schema_llama3.json")
    path = "../LLaMA-Factory-main/saves/FinGQL/schema_chinese/llama3.2_3b_instruct/lora/predict/generated_predictions.json"
    evaluate_EM_2(path)
    evaluate_EX_2(path, "schema_chinese_llama3.json")
