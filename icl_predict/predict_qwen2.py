import random

random.seed(2024)
from util import read_json_data, write_json_file
from LLM_utils import *

prompt_str_template = '''你是一位精通NebulaGraph的专家，请根据给定的知识图谱的Schema和Examples直接写出Question对应的GQL查询语句。
请注意GQL中使用的变量名.实体名.属性名，比如s.stock.name，而且所有的条件过滤都是使用 '==',比如s.stock.name=='Tom'。
请直接写出答案，不需要额外的解释。请直接写出答案，不需要额外的解释。请直接写出答案，不需要额外的解释。
Schema如下:
%s

Examples如下:
%s
Question: %s
GQL: 
'''


def predict_fiGQL():
    schema = read_json_data("../data/schema.json")
    schema_dic_en = schema["schema_dic_en"]
    # schema_dic_cn = schema["schema_dic_cn"]
    train_data = read_json_data("../data/final_data/train.json")
    test_data = read_json_data("../data/final_data/test.json")
    sampled_list = random.sample(train_data, 4)

    emample_str = ""
    for sample in sampled_list:
        Question = sample["Query"]
        GQL = sample["GQL"]
        emample_str += "Question:" + Question + "\n" + "GQL: " + GQL + "\n"
    result_list = []
    for data in test_data:
        Qid = data["Qid"]
        print(Qid)
        Question = data["Query"]
        GQL = data["GQL"]
        prompt = prompt_str_template % (schema_dic_en, emample_str, Question)
        res = get_qwen2_result(prompt)
        res = res.replace("GQL: ", "").replace("GQL", "").replace("```", "").replace("\n", " ").strip()
        print(res)
        print("-----------")
        result_list.append({"Qid": Qid, "label": GQL, "predict": res})

    write_json_file("./predict/qwen2.json", result_list)

if __name__ == '__main__':
    predict_fiGQL()
