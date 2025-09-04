import argparse
import json
from tqdm import tqdm
import datasets
import transformers
from transformers import AutoTokenizer, LlamaTokenizer

parser = argparse.ArgumentParser()
parser.add_argument("--schema_path", type=str,
                    help="Instruction 数据文件地址，文件中每一行都是json格式，包含一个输出和一个输出")
parser.add_argument("--input_file", type=str,
                    help="Instruction 数据文件地址，文件中每一行都是json格式，包含一个输出和一个输出")
parser.add_argument("--save_name", type=str, default=f"temp", help="经过tokenize之后的数据集的存放位置")
parser.add_argument("--prompt_key", type=str, default=f"prompt", help="你的jsonl文件里，Instruction 的输入字段是什么")
parser.add_argument("--target_key", type=str, default=f"target", help="你的jsonl文件里，Instruction 的输出字段是什么")
parser.add_argument("--prompt_type", type=str, default=f"original",
                    help="定义prompt的样式: ['original', 'original_schema', 'original_schema_chinese','original_schema_relative', 'original_schema_relative_chinese']")
args = parser.parse_args()


def read_json_data(source_file):
    with open(source_file, "r", encoding="utf8") as f:
        dataset = json.load(f)
    return dataset


def write_json_file(target_file, datas):
    print(len(datas))
    g = open(target_file, "w", encoding='utf-8')
    json.dump(datas, g, ensure_ascii=False, indent=2)
    g.close()


def schema_relative(example):
    tags = example["SubSchema_predict"]['nodes']
    edges = example["SubSchema_predict"]['edges']
    # tags = example['predict_tags']
    # edges = example['predict_edges']
    tags.sort()
    edges.sort()
    schema = 'Nodes: {'
    for t in tags:
        schema += str(schema_dic_en['Nodes'][t])
        schema += ','
    if schema[-1] == ',':
        schema = schema[:-1]
    schema += '}, "Relations": {'
    for e in edges:
        schema += str(schema_dic_en['Relations'][e])
        schema += ','
    if schema[-1] == ',':
        schema = schema[:-1]
    schema += '}'
    return schema


def schema_relative_chinese(example):
    tags = example["SubSchema_predict"]['nodes']
    edges = example["SubSchema_predict"]['edges']
    tags.sort()
    edges.sort()
    schema = '"Nodes": {'
    for t in tags:
        schema += str(schema_dic_cn['Nodes'][t])
        schema += ','
    if schema[-1] == ',':
        schema = schema[:-1]
    schema += '}, "Relations": {'
    for e in edges:
        schema += str(schema_dic_cn['Relations'][e])
        schema += ','
    if schema[-1] == ',':
        schema = schema[:-1]
    schema += '}'
    return schema


def preprocess(path, save_path, prompt_key, target_key, prompt_type):
    datas = read_json_data(path)
    new_data = []
    for example in datas:
        if prompt_type == 'original':
            prompt = prompt_str % example[prompt_key]
        elif prompt_type == 'schema':
            prompt = prompt_str_new % (json.dumps(schema_dic_en, ensure_ascii=False), example[prompt_key])
        elif prompt_type == 'schema_chinese':
            prompt = prompt_str_new % (json.dumps(schema_dic_cn, ensure_ascii=False), example[prompt_key])
        elif prompt_type == 'schema_relative':
            schema = schema_relative(example)
            prompt = prompt_str_new % (schema, example[prompt_key])
        elif prompt_type == 'schema_relative_chinese':
            schema = schema_relative_chinese(example)
            prompt = prompt_str_new % (schema, example[prompt_key])
        target = example[target_key]
        new_data.append({"instruction": prompt, "input": "", "output": target})
    write_json_file(save_path, new_data)


schema = read_json_data(args.schema_path)
schema_dic_en = schema["schema_dic_en"]
schema_dic_cn = schema["schema_dic_cn"]

prompt_str = '''你是一位精通NebulaGraph的专家，请根据给定的问题，直接写出对应的nGQL查询语句。
问题如下：
---
%s
---
下面写出nGQL查询语句：
---
'''

prompt_str_new = '''你是一位精通NebulaGraph的专家，请根据给定的知识图谱的Schema和问题，直接写出对应的nGQL查询语句。
Schema 如下：
---
%s
---
问题如下：
---
%s
---
下面写出nGQL查询语句：
---
'''


def read_json_data(source_file):
    with open(source_file, "r") as f:
        dataset = json.load(f)
    return dataset


def write_json_file(target_file, datas):
    g = open(target_file, "w")
    json.dump(datas, g, ensure_ascii=False, indent=2)
    g.close()


# 输入文件统一放在 data 文件夹下
# 输出文件统一放在 data/tokenized_data 文件夹下
input_file_path = f'{args.input_file}'
save_path = "./LLaMA-Factory-main/data/" + args.save_name + ".json"
preprocess(input_file_path, save_path, args.prompt_key, args.target_key, args.prompt_type)

data = read_json_data("./LLaMA-Factory-main/data/dataset_info.json")
if args.save_name not in data:
    data[args.save_name] = {"file_name": args.save_name + ".json"}
# print(data)
write_json_file("./LLaMA-Factory-main/data/dataset_info.json", data)
