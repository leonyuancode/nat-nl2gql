import random

random.seed(2024)
from util import read_json_data, write_json_file
from LLM_utils import *

prompt_str_template = '''你是一位精通Cypher的专家，请根据给定的知识图谱的Schema和Examples直接写出query对应的Cypher查询语句。
请直接写出答案，不需要额外的解释。请直接写出答案，不需要额外的解释。请直接写出答案，不需要额外的解释。
Schema如下:
%s

Examples如下:
%s
query: %s
Cypher: 
'''


def predict_ficypher():
    schema = read_json_data("../data/schema.json")
    # schema_dic_en = schema["schema_dic_en"]
    schema_dic_cn = schema["schema_dic_cn"]
    train_data = read_json_data("../data/train.json")
    test_data = read_json_data("../data/test.json")
    sampled_list = random.sample(train_data, 4)

    emample_str = ""
    for sample in sampled_list:
        query = sample["query"]
        cypher = sample["cypher"]
        emample_str += "query:" + query + "\n" + "cypher: " + cypher + "\n"
    result_list = []
    try:
        for data in test_data:
            Qid = data["Qid"]
            print(Qid)
            query = data["query"]
            cypher = data["cypher"]
            prompt = prompt_str_template % (schema_dic_cn, emample_str, query)
            # print(prompt)
            res = get_llm_result_deepbricks_3_5(prompt)
            res = res.replace("cypher: ", "").replace("cypher", "").replace("```", "").replace("\n", " ").strip()
            # res = get_llm_result_openrouter(prompt)
            print(res)
            print("-----------")
            result_list.append({"Qid": Qid, "label": cypher, "predict": res})
    finally:
        write_json_file("./predict/chatgpt_3.json", result_list)


if __name__ == '__main__':
    predict_ficypher()
