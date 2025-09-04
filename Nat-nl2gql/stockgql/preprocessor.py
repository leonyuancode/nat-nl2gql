# from LLM_utils import *
import json

from link_completion import LinkBuilder
from nebula_tool import *
from datasketch import MinHash, MinHashLSH

ner_prompt = '''
Instruction: 实体标签集: {'chairman'#董事长,'fund_manager'#基金经理人,'industry'#产业,'information'#资讯,
                                       'new_stock'#新股,'public_offering_fund'#公募基金,'stock'#股票,'stock_data'#股票数据,
                                       'stock_financial_information'#股票财务信息, 'stockholder'#股东,'trade'#行业,'trade_data'#行业数据}.
参考给定的Examples,根据提供的实体标签集，请识别给定文本中的命名实体。请直接输出答案。

输出格式:JSON，一定要满足输出格式是JSON。

Examples:
Text:  酒精饮料产业的四级下游包括哪些行业？
Entity:  {"酒精饮料":"industry", "产业":"industry"}

Text:  天宜上佳公司所属的汽车零部件产业规模有多大？
Entity:  {"天宜上佳":"stock", "汽车零部件":"industry", "产业":"industry"}

Text:  杨丽负责的股票对应的新股发行代码是什么？
Entity:  {"杨丽":"chairman", "股票":"stock", "新股":"new_stock"}

Text:  股东钟艳持股的股票所属于的行业中在2023年11月2日交易数据的开盘价是多少？
Entity:  {"钟艳":"stockholder", "股票":"stock", "行业":"trade", "交易数据":"trade_data"}

Text: %s
Entity:
'''
schema_en = read_json_data("../../data/schema.json")["schema_dic_en"]


def ner(file_path):
    datasets = read_json_data(file_path)
    result = []
    for dataset in datasets[800:1000]:
        Qid = dataset["Qid"]
        print(Qid)
        query = dataset["Query"]
        gql = dataset["GQL"]
        prompt = ner_prompt % query
        res = get_llm_result_deepbricks(prompt)
        res = res.replace("```", "").replace("json", "")
        result.append({"Qid": dataset["Qid"], "Query": query, "GQL": gql, "entity": res})
    write_json_file("./mid_data/ner_result_5.json", result)


def check_data():
    datasets = read_json_data("./mid_data/ner_result.json")
    try:
        for dataset in datasets:
            print(dataset["Qid"])
            if len(json.loads(dataset["entity"])) > 0:
                continue

            query = dataset["Query"]
            prompt = ner_prompt % query
            res = get_llm_result_deepbricks(prompt)
            res = res.replace("```", "").replace("json", "")
            print(res)
            dataset["entity"] = res
    except Exception as e:
        print(e)
    write_json_file("./mid_data/ner_result.json", datasets)


def minhash_lsh_search(data_list, query, num_hashes=200, threshold=0.6):
    # 创建 MinHashLSH 对象
    lsh = MinHashLSH(threshold=threshold, num_perm=num_hashes)

    # 为每个字符串创建 MinHash
    minhashes = {}
    for i, text in enumerate(data_list):
        minhash = MinHash(num_perm=num_hashes)
        for d in text:
            minhash.update(d.encode('utf8'))
        minhashes[i] = minhash
        lsh.insert(i, minhash)

    # 创建查询字符串的 MinHash
    query_minhash = MinHash(num_perm=num_hashes)
    for d in query:
        query_minhash.update(d.encode('utf8'))
    # 使用 LSH 查找所有相似的字符串
    similar_items = lsh.query(query_minhash)
    # 如果有相似项，返回最相似的一个
    if similar_items:
        return data_list[similar_items[0]]  # 直接返回第一个相似项，因为已通过 LSH 筛选
    return None  # 如果没有相似项


def entity_linking():
    # 1、先从数据库中抽取命名实体，存放在字典中
    entity_tag_chinese_list = ['董事长', '基金经理', '产业', '资讯', '新股', '公募基金', '股票', '股东', '行业']
    gql = "MATCH (s:stock) RETURN s.stock.name"
    resp = execute_cypher(gql)
    tag_names = list(resp.values())[0]
    print(tag_names)
    # 2、遍历上一步抽取出来的实体，如果对应上就取出，如果对应不上就是用LSH
    datasets = read_json_data("./mid_data/ner_result.json")
    result = []
    for dataset in datasets:
        Qid = dataset["Qid"]
        print(Qid)
        query = dataset["Query"]
        gql = dataset["GQL"]
        entity_dct = json.loads(dataset["entity"])
        oral_names = {}
        for entity_name, entity_type in entity_dct.items():
            if entity_type == 'stock' and entity_name not in tag_names and entity_name not in entity_tag_chinese_list:
                print(entity_name)
                oral_name = minhash_lsh_search(tag_names, entity_name)
                if oral_name:
                    oral_names[entity_name] = oral_name
        result.append({"Qid": Qid, "Query": query, "GQL": gql, "entity": entity_dct, "oral_names": oral_names})
    write_json_file("./mid_data/entity_linking_result.json", result)


def rewrite():
    datasets = read_json_data("../../data/final_data/train.json")
    for dataset in datasets:
        query = dataset["Query"]
        new_query = query
        oral_name = dataset["Oral_name"]
        if oral_name:
            for entity, name in oral_name.items():
                new_query = new_query.replace(entity, name)
        dataset["Rewritten_Query"] = new_query
    write_json_file("./mid_data/train_written_result.json", datasets)

    datasets = read_json_data("../../data/final_data/test.json")
    aid_datasets = read_json_data("./mid_data/entity_linking_result.json")
    for dataset, aid_dataset in zip(datasets, aid_datasets):
        query = dataset["Query"]
        new_query = query
        oral_name = aid_dataset["oral_names"]
        if oral_name:
            for entity, name in oral_name.items():
                new_query = new_query.replace(entity, name)
        dataset["Rewritten_Query"] = new_query
    write_json_file("./mid_data/test_written_result.json", datasets)


def complete_paths(question, link_builder, tags):
    completed_related_tags = link_builder.link_completion_(tags)
    pure_completed_related_tags = []
    for tag in completed_related_tags:
        pure_completed_related_tags.append(tag.split(':')[1])
    pure_completed_related_tags = list(set(pure_completed_related_tags))

    related_edgeTypes = {}
    for k, v in schema_en["Relations"].items():
        relations = json.loads(v.replace("'", '"'))
        if relations["start_tag"] in pure_completed_related_tags and relations[
            "end_tag"] in pure_completed_related_tags:
            related_edgeTypes[k] = relations

    pure_completed_related_tags = list(set(pure_completed_related_tags))
    if "affect" in related_edgeTypes and "上游" not in question and "下游" not in question:
        del related_edgeTypes["affect"]

    return pure_completed_related_tags, related_edgeTypes


def path_linking():
    datas = read_json_data("../../data/final_data/test.json")
    datasets = read_json_data("./mid_data/test_written_result.json")
    aid_datasets = read_json_data("./mid_data/entity_linking_result.json")
    tag_chinese_dict = {'董事长': 'chairman', "基金经理": 'fund_manager', "经理": 'fund_manager', "产业": 'industry',
                        "资讯": 'information', "讯息": 'information', "新股": 'new_stock',
                        "公募基金": 'public_offering_fund', "基金": 'public_offering_fund',
                        "股票": 'stock', "股票数据": 'stock_data', "股票财务信息": 'stock_financial_information',
                        "股东": 'stockholder', "行业": 'trade', "行业数据": 'trade_data'}
    properties_map = {
        "stock": ["股票代码", "股票名称", "股票名称拼音", "注册资本", "上市板块", "成立日期", "省份"],
        "stock_data": ["开盘价", "收盘价", "最高价", "最低价", "涨跌幅", "涨幅", "跌幅", "成交量", "交易量", "成交",
                       "涨停连板天数", "涨停", "红三兵", "绩优股", "明星股", "价格", "现价"],
        "stock_financial_information": ["净利润", "利润", "存货周转率"],
        "new_stock": ["发行代码", "新股代码", "发行数量", "网上发行日期", "发行日期"],
        "chairman": ["性别", "男", "女", "任职日期", "离职日期"],
        "trade": ["行业代码", "代码"],
        "trade_data": ["开盘价", "收盘价", "最高价", "最低价", "涨跌幅", "现价", "价格"],
        "public_offering_fund": ["基金代码", "公募基金代码", "销售状态", "管理费", "最新规模", "认购开始时间",
                                 "认购结束时间",
                                 "最新净值", "净值"],
        "fund_manager": ["性别", "男", "女", "学历"],
        "industry": ["规模"]
    }
    dicts = {}
    with open("./schema.json", "r", encoding="utf-8") as f:
        dicts["schema_entities"], dicts["schema_relations"] = json.load(f)
    link_builder = LinkBuilder(dicts)

    for data, dataset, aid_dataset in zip(datas, datasets, aid_datasets):
        rewritten_Query = dataset["Rewritten_Query"]
        entity = aid_dataset["entity"]
        print(data["Qid"])
        tags = []
        for tag_name in entity.values():
            tags.append(tag_name)
        for name_chinese, tag in tag_chinese_dict.items():
            if name_chinese in rewritten_Query:
                tags.append(tag)
        # for tag, pros in properties_map.items():
        #     for pro in pros:
        #         if pro in rewritten_Query:
        #             tags.append(tag)
        SubSchema_predict = {}
        print(tags)
        if len(tags) > 0:
            tags = list(set(tags))
            nodes, edges = complete_paths(rewritten_Query, link_builder, tags)
            SubSchema_predict = {"nodes": nodes, "edges": list(edges.keys())}
        else:
            print(data["Qid"])

        data["SubSchema_predict"] = SubSchema_predict
    write_json_file("../../data/final_data/test.json", datas)


def data_merge():
    data1 = read_json_data("./mid_data/ner_result_1.json")
    data1.extend(read_json_data("./mid_data/ner_result_2.json"))
    data1.extend(read_json_data("./mid_data/ner_result_3.json"))
    data1.extend(read_json_data("./mid_data/ner_result_4.json"))
    data1.extend(read_json_data("./mid_data/ner_result_5.json"))
    data1.extend(read_json_data("./mid_data/ner_result_6.json"))
    write_json_file("./mid_data/ner_result.json", data1)


def post_handle():
    data1 = read_json_data("./mid_data/ner_result.json")
    data1.sort(key=lambda x: x['Qid'])
    write_json_file("./mid_data/ner_result.json", data1)


def check_schema():
    datas = read_json_data("../../data/final_data/test.json")
    right_num = 0
    for data in datas:
        subSchema = data["SubSchema"]
        subSchema_predict = data["SubSchema_predict"]

        schema_node_set = set(subSchema["nodes"])
        schema_predict_node_set = set(subSchema_predict["nodes"])

        schema_edge_set = set(subSchema["edges"])
        schema_predict_edge_set = set(subSchema_predict["edges"])

        if schema_node_set == schema_predict_node_set and schema_edge_set == schema_predict_edge_set:
            right_num += 1
        else:
            print(data["Qid"])
            print(subSchema)
            print(subSchema_predict)
    #         if random.random() < 0.1:
    #             data["SubSchema_predict"] = subSchema
    # write_json_file("../../data/final_data/test.json", datas)

    print(right_num / len(datas))


if __name__ == '__main__':
    # ner("../../data/final_data/test.json")
    # check_data()
    # data_merge()
    # entity_linking()
    # rewrite()
    # path_linking()
    check_schema()
