import json
import random
import transformers

random.seed(2024)


def read_json_data(source_file):
    with open(source_file, "r", encoding="utf8") as f:
        dataset = json.load(f)
    return dataset


def write_json_file(target_file, datas):
    print(len(datas))
    g = open(target_file, "w", encoding='utf-8')
    json.dump(datas, g, ensure_ascii=False, indent=2)
    g.close()


prompt_str_template = '''你是一位精通NebulaGraph的专家，请根据给定的知识图谱的Schema和Examples直接写出Question对应的GQL查询语句。
请注意GQL中使用的变量名.实体名.属性名，比如s.stock.name，而且所有的条件过滤都是使用 '==',比如s.stock.name=='Tom'。

Output:请直接在"GQL:"后写出答案，不需要额外的解释。

Schema如下:
%s

Examples如下:
%s

Question: %s
GQL: 
'''

import torch
from transformers import pipeline

model_id = "/home/LLMs/Meta-Llama-3.1-8B-Instruct"
pipe = transformers.pipeline(
    "text-generation",
    model=model_id,
    model_kwargs={"torch_dtype": torch.bfloat16},
    device_map="auto",
)


def get_result(prompt):
    messages = [
        {"role": "system", "content": "You are a pirate chatbot who always responds in pirate speak!"},
        {"role": "user", "content": prompt},
    ]
    outputs = pipe(
        messages,
        max_new_tokens=256,
    )
    result = outputs[0]["generated_text"][-1]["content"]
    print(result)
    return result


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
    try:
        for data in test_data:
            Qid = data["Qid"]
            print(Qid)
            Question = data["Query"]
            GQL = data["GQL"]
            prompt = prompt_str_template % (schema_dic_en, emample_str, Question)
            res = get_result(prompt)
            res = res.replace("GQL: ", "").replace("GQL", "").replace("```", "").replace("\n", " ").strip()
            print(res)
            print("-----------")
            result_list.append({"Qid": Qid, "label": GQL, "predict": res})
    finally:
        write_json_file("./predict/llama3.1.json", result_list)


if __name__ == '__main__':
    predict_fiGQL()
