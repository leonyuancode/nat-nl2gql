import collections
import copy
import random
import time
from collections import Counter
from random import shuffle
from prompt import *
from LLM_utils import *
from nebula_tool import *
import re

from nebula3.data.DataObject import ValueWrapper, DateWrapper, Null

examples = read_json_data("./data/examples_cn.json")
schema_en = read_json_data("data/schema.json")["schema_dic_en"]
schema_cn = read_json_data("data/schema.json")["schema_dic_cn"]

entity_names = read_json_data("./data/entity_names.json")

aug_prompt = '''
任务描述：在所给的Question中，实体的具体的名字或者时间，数字，字符用[字符]代替的,stock用[s]代替，chairman用[c]代替，stockholder用[h]代替，trade用[t]代替，public_offering_fund用[p]代替，fund_manager用[f]代替，industry用[i]代替,[d]表示时间,[m]表示数字,[e]表示字符。
我想变换问题的提问风格，请帮我生成2个和所给的question意思一样，但是不同问法的问题，在1. 2.  后直接写出问题，不要多余的输出。
Question: %s
1. 
2.
'''


def get_sunschema_str(subschema):
    nodes = []
    edges = []
    subs = subschema.split(" ")
    chain = ""
    for index, value in enumerate(subs):
        if index % 2 == 0:
            nodes.append(value)
            chain += "(" + value + ")"
        else:
            edges.append(value)
            chain += " - [" + value + "] -> "
    subSchema_dct = {}
    nodes_dct = {}
    edges_dct = {}
    for tag in nodes:
        node_schema = schema_cn["Nodes"][tag]
        nodes_dct[tag] = node_schema
    for edge in edges:
        edge_schema = schema_cn["Relations"][edge]
        edges_dct[edge] = edge_schema
    subSchema_dct["Nodes"] = nodes_dct
    subSchema_dct["Relations"] = edges_dct
    subSchema_str = json.dumps(subSchema_dct, ensure_ascii=False)
    return chain, subSchema_str


def check_data_formal(data):
    keys_to_check = ["Type", "Query", "GQL"]
    all_keys_exist = all(key in data for key in keys_to_check)
    return all_keys_exist


def check_genarate_gql(subschema, gql):
    nodes = []
    edges = []
    subs = subschema.split(" ")
    for index, value in enumerate(subs):
        if index % 2 == 0:
            nodes.append(value)
        else:
            edges.append(value)

    nodes = list(set(nodes))
    edges = list(set(edges))

    nodes_gql = get_tags_from_gql(gql)
    edges_gql = get_edge_from_gql(gql)

    return True if Counter(nodes) == Counter(nodes_gql) and Counter(edges) == Counter(edges_gql) else False


def LLM_result_handle(data_str):
    data_items = data_str.strip().split('\n\n')
    data_list = []
    for item in data_items:
        try:
            lines = item.split('\n')
            item_dict = {}
            for line in lines:
                key, value = line.split(': ', 1)
                item_dict[key] = value
            data_list.append(item_dict)
        except Exception as e:
            print(item)
            pass
    return data_list


def generate_data_by_subschema(subschema):
    chain, subSchema_str = get_sunschema_str(subschema)
    prompt = get_generate_prompt(chain, subSchema_str)
    print(prompt)
    result = get_llm_result_deepbricks(prompt)
    # result = get_llm_result_openrouter(prompt)
    datas = LLM_result_handle(result)
    data_list = []
    for data in datas:
        try:
            if not check_data_formal(data):
                continue
            gql = data["GQL"]
            if not check_genarate_gql(subschema, gql):
                continue
            data["SubSchema"] = subSchema_str
            data_list.append(data)
        except Exception as e:
            print(e)
    return data_list


def generate_raw_data(subschema_path, target_file_path, generate_num):
    subSchemas = read_txt(subschema_path)
    result_list = []
    for subSchema in subSchemas:
        print(subSchema)
        for _ in range(generate_num):
            data_list = generate_data_by_subschema(subSchema)
            result_list.extend(data_list)
            print(len(result_list))

    # 将数据中的每个字典按特定顺序排序
    # ordered_datas = [order_dict(d) for d in result_list]
    # write_json_file(target_file_path, ordered_datas)


def data_merge():
    datas = []
    for i in range(0, 5):
        datas.extend(read_json_data("./data/raw_data/generate_%d_hop.json" % i))
    datasets = []
    questions_lst = []
    for data in datas:
        question = data["Query"]
        if question not in questions_lst:
            questions_lst.append(question)
            datasets.append(data)

    shuffle(datasets)
    write_json_file("data/raw_data/raw_data.json", datasets)


def generate_data():
    generate_num_lst = [3, 6, 9, 12, 15]
    for i in range(0, 5):
        generate_data("./data/schema_data/subschema_%d_hop.txt" % i, "./data/raw_data2/generate_%d_hop.json" % i,
                      generate_num_lst[i])
    data_merge()


def random_mask_number(n, old_cypher):
    cypher = old_cypher.upper()

    strs = cypher.split("RETURN")
    if len(strs) > 1 and '[m]' in strs[1]:
        cypher = strs[1]
    else:
        cypher = strs[0]
    # is_stockholder_of.shareholding_ratio 10-30
    # is_stockholder_of.circulation_shareholding_ratio 10-30
    if "is_stockholder_of.shareholding_ratio" in cypher or "is_stockholder_of.circulation_shareholding_ratio" in cypher:
        min_n = 10
        max_n = 30
    # public_offering_fund.management_fee  10-100
    # industry.scale  10-100
    # new_stock.amount 10-100
    # hold.position_ratio 0-100
    elif "public_offering_fund.management_fee" in cypher or "industry.scale" in cypher or "new_stock.amount" in cypher or "hold.position_ratio" in cypher:
        min_n = 10
        max_n = 100
    # hold.position_amount 1000000-10000000
    elif "hold.position_amount" in cypher:
        min_n = 1000000
        max_n = 10000000
    # public_offering_fund.net_worth 2000000-20000000
    elif "public_offering_fund.net_worth" in cypher:
        min_n = 2000000
        max_n = 20000000
    # stock.registered_capital 100-10000
    # stock_financial_information.net_profit  100-1000
    elif "stock.registered_capital" in cypher or "stock_financial_information.net_profit" in cypher:
        min_n = 100
        max_n = 1000
    # stock_financial_information.inventory_turnover 10-50
    elif "stock_financial_information.inventory_turnover" in cypher:
        min_n = 10
        max_n = 50
    elif "stock_financial_information.year" in cypher:
        min_n = 2021
        max_n = 2023
    # stock_data.opening_price 1-10
    # stock_data.closing_price 1-10
    # stock_data.maximum_price 1-10
    # stock_data.minimum_price 1-10
    # stock_data.range 1-10
    # stock_data.volume 1-10
    # stock_data.raising_limit_days 1-5
    # trade_data.opening_price 1-10
    # trade_data.closing_price 1-10
    # trade_data.maximum_price 1-10
    # trade_data.minimum_price 1-10
    # trade_data.range 1-10
    # limit 1-10
    else:
        min_n = 5
        max_n = 10
    if n == 1:
        return random.randint(min_n, max_n)
    else:
        number1 = random.randint(min_n, max_n)
        number2 = number1 + random.randint(min_n, max_n)
        return number1, number2


def find_mask_words(cypher, mask_words):
    return re.findall(r'\[%s\d*\]' % mask_words, cypher)


def fill_gql_mask(question, cypher):
    masked_entity_words = {}
    for entity, mask_word in mask_words.items():
        match_words = find_mask_words(cypher, mask_word)

        for word in match_words:
            name = random.choice(entity_names[entity])
            question = question.replace(word, name)
            cypher = cypher.replace(word, name)
            masked_entity_words[word] = name

    if '[ee]' in cypher:
        name = random.choice(["sh", "zh", "sz"])
        question = question.replace('[ee]', name)
        cypher = cypher.replace('[ee]', name)

    if '[x]' in cypher:
        name = random.choice(["赵", "钱", "孙", "李", "周", "吴", "郑", "王", "谭"])
        question = question.replace('[x]', name)
        cypher = cypher.replace('[x]', name)

    if '[d]' in cypher:
        time_question, time_cypher = generate_random_date()
        question = question.replace('[d]', time_question)
        cypher = cypher.replace('[d]', time_cypher)

    if '[d1]' in cypher and '[d2]' in cypher:
        time_question, time_cypher, time_question_2, time_cypher_2 = generate_random_date(2)
        question = question.replace('[d1]', time_question)
        cypher = cypher.replace('[d1]', time_cypher)
        question = question.replace('[d2]', time_question_2)
        cypher = cypher.replace('[d2]', time_cypher_2)

    while '[e]' in cypher:
        if "ENDS WITH" in cypher:
            name = random.choice(["科技", "有限公司", "银行", "证券", "科技", "制药", "能源"])
        elif "STARTS WITH" in cypher:
            name = random.choice(["中国", "北京", "上海", "深圳", "南京", "杭州"])
        else:
            name = random.choice(
                ["中国", "北京", "上海", "深圳", "南京", "杭州", "科技", "有限公司", "银行", "证券", "科技", "制药",
                 "能源"])
        question = question.replace('[e]', name, 1)
        cypher = cypher.replace('[e]', name, 1)

    if "[m]" in cypher:
        if "LIMIT [m]" in cypher or "-[m]" in cypher or "+[m]" in cypher:  # order or days
            number = random.randint(5, 10)
        else:
            number = random_mask_number(1, cypher)
        question = question.replace("[m]", str(number))
        cypher = cypher.replace("[m]", str(number))

    while '[m1]' in cypher and '[m2]' in cypher:
        number1, number2 = random_mask_number(2, cypher)
        question = question.replace("[m1]", str(number1))
        cypher = cypher.replace("[m1]", str(number1))
        question = question.replace("[m2]", str(number2))
        cypher = cypher.replace("[m2]", str(number2))

    return question, cypher, masked_entity_words


def check_valid_mask_data(data):
    question, cypher, masked_entity_words = fill_gql_mask(data[0], data[1])
    print(cypher)
    resp = execute_cypher(cypher)
    print(resp)
    if resp is None:
        return False
    return True


def data_split(ori_path, train_path, dev_path, test_path):
    dataset = read_json_data(ori_path)
    random.shuffle(dataset)
    random.shuffle(dataset)
    random.shuffle(dataset)

    train_data = dataset[:int(0.7 * len(dataset))]
    dev_data = dataset[int(0.7 * len(dataset)):int(0.8 * len(dataset))]
    test_data = dataset[int(0.8 * len(dataset)):]
    write_json_file(train_path, train_data)
    write_json_file(dev_path, dev_data)
    write_json_file(test_path, test_data)


def check_mask_data(source_path, target_path):
    dataset = read_json_data(source_path)
    success_result = []
    failed_result = []
    for data in dataset:
        print(data["Query"])
        fail_num = 0
        while fail_num < 10:
            flag = check_valid_mask_data((data["Query"], data["GQL"]))
            if flag:
                success_result.append(data)
                break
            else:
                fail_num += 1
        if fail_num == 10:
            failed_result.append(data)
    write_json_file(target_path, failed_result)


def fill_data(ori_path, new_path):
    datasets = read_json_data(ori_path)
    random.shuffle(datasets)
    random.shuffle(datasets)
    random.shuffle(datasets)
    result = []
    i = -1
    for data in datasets:
        try:
            i += 1
            print(i)
            query = data["Query"]
            gql = data["GQL"]
            fail_num = 0
            while fail_num < 100:
                query_new, gql_new, masked_entity_words = fill_gql_mask(query, gql)
                resp = execute_cypher(gql_new)
                if resp is not None and resp != {}:
                    json.dumps(resp, ensure_ascii=False)
                    data["Query_filled"] = query_new
                    data["GQL_filled"] = gql_new
                    data["Masked_name"] = masked_entity_words
                    data["Answer"] = resp
                    result.append(data)
                    break
                else:
                    fail_num += 1
        except Exception as e:
            print(data)
    write_json_file(new_path, result)


def check_equal_mask_words(pre_question, post_question):
    # 提取括号内的内容
    content1 = set([match for match in re.findall(r'\[([^\]]+)\]', pre_question)])
    content2 = set([match for match in re.findall(r'\[([^\]]+)\]', post_question)])

    # 判断两个字符串包含的括号内的内容是否一样
    if content1 == content2:
        return True
    else:
        return False


def generate_augmented_data(query):
    result = []
    prompt = aug_prompt % query
    res = get_llm_result_deepbricks(prompt)
    pattern = r"\d+\.\s(.+)"  # 匹配序号后的内容
    if res is not None:
        res = res.split("\n")
        for d in res:
            # 使用re.match匹配模式
            match = re.match(pattern, d)
            if match:
                # 获取捕获的内容
                new_question = match.group(1)
                if check_equal_mask_words(query, new_question):
                    result.append(new_question)
            else:
                print(d)

    return result


def aug_data(ori_path, new_path):
    print(ori_path)
    datasets = read_json_data(ori_path)
    new_datasets = []
    i = 0
    for data in datasets:
        i += 1
        print(i)
        new_datasets.append(data)
        Type = data["Type"]
        query = data["Query"]
        GQL = data["GQL"]
        SubSchema = ""
        try:
            datas = generate_augmented_data(query)
            for q in datas:
                new_datasets.append({"Type": Type, "Query": q, "GQL": GQL, "SubSchema": SubSchema})
        except Exception as e:
            print(data)
    write_json_file(new_path, new_datasets)


def data_colloquial(ori_path, new_path):
    datasets = read_json_data(ori_path)
    print(len(datasets))
    result = []
    for data in datasets:
        result.append(data)
        name_dct = data["Masked_name"]
        query = data["Query_filled"]
        oral_dct = {}
        if "[s]" in name_dct.keys():
            v = name_dct["[s]"]
            if "科技" in v:
                r = random.randint(1, 10)
                if r >= 5:
                    v1 = v.replace("科技", "")
                    query2 = query.replace(v, v1)
                    new_data = copy.deepcopy(data)
                    new_data["Query_filled"] = query2
                    oral_dct["[s]"] = v1
                    new_data["Oral_name"] = oral_dct
                    result.append(new_data)

        data["Oral_name"] = oral_dct

    write_json_file(new_path, result)


def data_formal(path):
    datasets = read_json_data(path)
    random.shuffle(datasets)
    random.shuffle(datasets)
    random.shuffle(datasets)
    result = []
    i = 1
    for dataset in datasets:
        query = dataset["Query"].strip()
        query_fill = dataset["Query_filled"].strip()
        dataset["Query"] = query
        dataset["Query_filled"] = query_fill
        # 创建一个有序字典，按指定顺序排列键
        new_data = {"Qid": i, "Type": dataset["Type"].strip(), "Query_masked": dataset["Query"].strip(),
                    "GQL_masked": dataset["GQL"].strip(),
                    "Query": dataset["Query_filled"].strip(), "GQL": dataset["GQL_filled"].strip(),
                    "SubSchema": dataset["SubSchema"], "Masked_name": dataset["Masked_name"],
                    "Oral_name": dataset["Oral_name"], "Answer": dataset["Answer"]}
        result.append(new_data)
        i += 1
    write_json_file(path, result)


def get_edge_from_cypher(cypher):
    pattern = r'\[.*?:(\w+)\]'
    return list(set(re.findall(pattern, cypher)))


def get_tags_from_cypher(cypher):
    # return list(set(re.findall(r'\([^)]*:(\w+)\)', cypher)))
    return list(set(re.findall(r'\(\w+:(\w+)', cypher)))


def add_nodes_edges(source):
    dataset = read_json_data(source)
    for data in dataset:
        SubSchema = dict()
        SubSchema["nodes"] = get_tags_from_cypher(data["GQL"])
        SubSchema["edges"] = get_edge_from_cypher(data["GQL"])
        # ss=json.dumps(SubSchema, ensure_ascii=False, indent=4)
        data["SubSchema"] = SubSchema
    write_json_file(source, dataset)


def generate():
    # data_split("data/mid_data/checked_mask_data.json", "data/mid_data/checked_train_data.json",
    #            "data/mid_data/checked_dev_data.json", "data/mid_data/checked_test_data.json")
    # check_mask_data("data/mid_data/checked_train_data.json","data/mid_data/failed_train_data.json")
    # check_mask_data("data/mid_data/checked_test_data.json","data/mid_data/failed_test_data.json")
    # check_mask_data("data/mid_data/checked_dev_data.json", "data/mid_data/failed_dev_data.json")
    # check_mask_data("data/mid_data/checked_add_data.json", "data/mid_data/failed_add_data.json")

    # aug_data("data/mid_data/checked_dev_data.json", "data/mid_data/masked_dev_data.json")
    # aug_data("data/mid_data/checked_test_data.json", "data/mid_data/masked_test_data.json")
    # aug_data("data/mid_data/checked_train_data.json", "data/mid_data/masked_train_data.json")
    #
    # fill_data("data/mid_data/masked_train_data.json", "data/mid_data/train_data.json")
    # fill_data("data/mid_data/masked_dev_data.json", "data/mid_data/dev_data.json")
    # fill_data("data/mid_data/masked_test_data.json", "data/mid_data/test_data.json")

    data_colloquial("data/mid_data/train_data.json", "data/final_data/train.json")
    data_colloquial("data/mid_data/dev_data.json", "data/final_data/dev.json")
    data_colloquial("data/mid_data/test_data.json", "data/final_data/test.json")

    add_nodes_edges("data/final_data/train.json")
    add_nodes_edges("data/final_data/dev.json")
    add_nodes_edges("data/final_data/test.json")

    data_formal("data/final_data/train.json")
    data_formal("data/final_data/dev.json")
    data_formal("data/final_data/test.json")
    pass


def data_hop_cacl():
    paths = ["./data/final_data/train.json", "./data/final_data/dev.json", "./data/final_data/test.json"]
    for path in paths:

        datas = read_json_data(path)
        print(len(datas))
        hops = collections.defaultdict(int)
        for data in datas:
            gql = data["GQL"]
            cnt = gql.count("->")
            hops[cnt] += 1
        print(dict(hops))


def add_data():
    import pandas as pd
    path = "./data/mid_data/add.xlsx"
    df = pd.read_excel(path, names=['question', 'gql'])
    res = []
    for index, row in df.iterrows():
        Query = row["question"]
        GQL = row["gql"]
        res.append({"Type": "", "Query": Query, "GQL": GQL})
    write_json_file("./data/mid_data/checked_add_data.json", res)


def add_datas():
    add_data = read_json_data("./data/mid_data/checked_add_data.json")
    shuffle(add_data)
    write_json_file("./data/mid_data/checked_add_data.json", add_data)


def extract_differences(original_sentence, current_sentence):
    differences = {}
    i, j = 0, 0  # i遍历原始句子，j遍历当前句子
    placeholder = None

    while i < len(original_sentence) and j < len(current_sentence):
        if original_sentence[i] == '[':  # 遇到占位符开始
            # 提取占位符名
            placeholder_start = i
            while i < len(original_sentence) and original_sentence[i] != ']':
                i += 1
            placeholder = original_sentence[placeholder_start:i + 1]  # 获取完整的占位符，如[i1]
            i += 1

            # 找出current_sentence中的对应内容
            content_start = j
            while j < len(current_sentence) and (
                    i >= len(original_sentence) or current_sentence[j:j + (len(original_sentence) - i)] != original_sentence[i:]):
                j += 1
            content = current_sentence[content_start:j]

            # 存储替换的内容
            differences[placeholder] = content
        else:
            # 若当前字符相同，则继续比较下一个字符
            if original_sentence[i] == current_sentence[j]:
                i += 1
                j += 1
            else:
                return "句子结构不同，无法比较。"

    # 可选过滤逻辑
    res = {}
    for key, value in differences.items():
        if 'd' in key or 'm' in key or 'e' in key:
            continue
        res[key] = value

    return res

def post_handle():
    datasets = read_json_data("data/final_data/test.json")
    result = []
    for dataset in datasets:
        print(dataset["Qid"])
        Query_masked = dataset["Query_masked"]
        Query = dataset["Query"]
        Masked_name = extract_differences(Query_masked, Query)
        if type(Masked_name) == dict:
            for k, v in Masked_name.items():
                if "公司" in v:
                    new_v = v.replace("公司", "")
                    Query = Query.replace(v, new_v)

        SubSchema = dict()
        SubSchema["nodes"] = get_tags_from_cypher(dataset["GQL"])
        SubSchema["edges"] = get_edge_from_cypher(dataset["GQL"])
        Answer = execute_cypher(dataset["GQL"])
        # 创建一个有序字典，按指定顺序排列键
        new_data = {"Qid": dataset["Qid"], "Query_masked": Query_masked, "GQL_masked": dataset["GQL_masked"],
                    "Query": Query, "GQL": dataset["GQL"], "SubSchema": SubSchema,
                    "Masked_name": Masked_name, "Oral_name": dataset["Oral_name"], "Answer": Answer}
        result.append(new_data)
    write_json_file("data/final_data/test.json", result)


def check_orial_name_not_empty():
    datasets=read_json_data("./data/final_data/train.json")
    for dataset in datasets:
        if dataset["Oral_name"] and len(dataset["SubSchema"]["nodes"])>=3:
            print(dataset["Qid"])


def check_data_refor():
    datasets = read_json_data("./data/final_data/test.json")
    for dataset in datasets:
        if "SubSchema_predict" in dataset:
             del dataset["SubSchema_predict"]
    write_json_file("./data/final_data/test.json",datasets)



if __name__ == "__main__":
    # generate_raw_data("./data/schema_data/subschema_1_hop.txt","",3)
    # generate()
    # data_hop_cacl()
    # post_handle()
    # check_orial_name_not_empty()
    check_data_refor()
    pass
