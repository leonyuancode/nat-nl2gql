import ast
import datetime
import json
import random
import re
from collections import OrderedDict

import pandas as pd


def read_txt(path):
    datas = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f.readlines():
            datas.append(line.strip())
        f.close()
    return datas


def write_txt(path, data):
    print("write_txt", len(data))
    with open(path, 'w', encoding='utf-8') as f:
        for line in data:
            f.write(line)
            f.write("\n")
        f.close()


def read_json_data(source_file):
    with open(source_file, "r", encoding="utf8") as f:
        dataset = json.load(f)
    return dataset


def write_json_file(target_file, datas):
    print(len(datas))
    g = open(target_file, "w", encoding='utf-8')
    json.dump(datas, g, ensure_ascii=False, indent=2)
    g.close()


# 函数将每个字典按特定顺序转换为OrderedDict
def order_dict(d):
    keys_order = ["Type", "Query", "GQL", "SubSchema"]
    return OrderedDict((k, d[k]) for k in keys_order)


def get_question_and_cypher_openai_response(input_string):
    result = []
    # 使用正则表达式提取question和cypher
    question_matches = re.findall(r'question: (.+?)(?:\ncypher:|$)', input_string, re.DOTALL)
    cypher_matches = re.findall(r'cypher: (.+?)(?:\n\n|$)', input_string, re.DOTALL)

    # 打印结果
    for question, cypher in zip(question_matches, cypher_matches):
        result.append((question.strip(), cypher.strip()))
    return result


def get_example_from_xlsx(path):
    df = pd.read_excel(path)
    examples_dct = {}
    for data in df.values:
        question_type = data[0]
        question = data[2]
        cypher = data[3]
        if question_type not in examples_dct:
            examples_dct[question_type] = []
        examples_dct[question_type].append(
            {"question": question, "cypher": cypher})

    write_json_file("./raw_data/examples_new.json", examples_dct)


# 生成随机的日期
def generate_random_date(num=1):
    # 将开始日期和结束日期转换为日期对象
    start_date = datetime.datetime(2023, 11, 1)
    end_date = datetime.datetime(2023, 12, 1)
    start_date = start_date.date()
    end_date = end_date.date()

    random_date = start_date + datetime.timedelta(days=random.randint(0, (end_date - start_date).days))

    y = random_date.year
    mo = random_date.month
    da = random_date.day
    # 问题中的时间
    time_question = random.choice(
        [str(y) + "年" + str(mo) + "月" + str(da) + "日", str(y) + "/" + str(mo) + "/" + str(da),
         str(y) + "." + str(mo) + "." + str(da)])
    # cypher用到的时间
    time_cypher = str(random_date)

    if num == 2:
        random_date2 = random_date + datetime.timedelta(days=random.randint(0, (end_date - random_date).days))
        y = random_date2.year
        mo = random_date2.month
        da = random_date2.day
        time_question_2 = random.choice(
            [str(y) + "年" + str(mo) + "月" + str(da) + "日", str(y) + "/" + str(mo) + "/" + str(da),
             str(y) + "." + str(mo) + "." + str(da)])
        time_cypher_2 = str(random_date)
        return time_question, time_cypher, time_question_2, time_cypher_2

    return time_question, time_cypher


def check_equal_mask_words(pre_question, post_question):
    # 提取括号内的内容
    content1 = set([match for match in re.findall(r'\[([^\]]+)\]', pre_question)])
    content2 = set([match for match in re.findall(r'\[([^\]]+)\]', post_question)])

    # 判断两个字符串包含的括号内的内容是否一样
    if content1 == content2:
        return True
    else:
        return False


def str_to_dict(str_data):
    converted_dict = ast.literal_eval(str_data)
    return converted_dict
