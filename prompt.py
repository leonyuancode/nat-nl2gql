from util import *
from schema_utils import *

examples = read_json_data("./data/examples_cn.json")
schema_en = read_json_data("data/schema.json")["schema_dic_en"]
schema_cn = read_json_data("data/schema.json")["schema_dic_cn"]

type_desc = {
    "实体属性": "生成的question和nGQL都和Nodes以及相关的属性相关",
    "数值排序": "生成的question和nGQL都是和Nodes数值属性排序相关",
    "关系推断": "生成的question和nGQL都是和Nodes，Relations以及其关系推理相关",
    "是否问题": "生成的question和nGQL都和‘是否’或‘有没有’相关",
    "关系过滤": "生成的question和nGQL都和Nodes，Relations以及其关系的筛选相关",
    "属性比较": "生成的question和nGQL都和Nodes，Relations的属性比较相关",
    "关系属性": "生成的question和nGQL都和Relations里的properties相关",
    "字符串过滤": "生成的question和nGQL都和Nodes字符串属性过滤相关"
}


def load_examples():
    datasets = []
    datasets.extend(read_json_data("./data/raw_data/generate_0_hop.json"))
    datasets.extend(read_json_data("./data/raw_data/generate_1_hop.json"))
    datasets.extend(read_json_data("./data/raw_data/generate_2_hop.json"))
    datasets.extend(read_json_data("./data/raw_data/generate_3_hop.json"))
    datasets.extend(read_json_data("./data/raw_data/generate_4_hop.json"))

    data_dct = {}
    for k, v in type_desc.items():
        data_dct[v] = []

    for data in datasets:
        typ = data["Type"]
        if typ in data_dct:
            data_dct[typ].append(data)
    return data_dct


data_dct = load_examples()


def get_random_example_prompt():
    result = []
    for tpe, data in data_dct.items():
        result.append(data[random.randint(0, len(data) - 1)])
    demonstrations = []
    random.shuffle(result)
    for example in result:
        typ = example["Type"]
        query = example["Query"]
        gql = example["GQL"]
        subs = example["SubSchema"]
        demonstration = "SubSchema: " + subs + "\n" + "Type: " + typ + "\n" + "Query: " + query + "\n" + "GQL: " + gql + "\n"
        demonstrations.append(demonstration)
    demonstrations_str = '\n'.join(demonstrations)
    return demonstrations_str


def get_example_prompt():
    demonstrations = []
    random.shuffle(examples)
    for example in examples:
        typ = example["查询类型"]
        query = example["NL 模板"]
        gql = example["GQL 模板"]
        subs = example["SubSchema"]
        demonstration = "SubSchema: " + subs + "\n" + "Type: " + type_desc[
            typ] + "\n" + "Query: " + query + "\n" + "GQL: " + gql + "\n"
        demonstrations.append(demonstration)
    demonstrations_str = '\n'.join(demonstrations)
    return demonstrations_str


def get_generate_prompt(chain, schema):
    instruction = '''
任务描述：请你作为一个图数据库的专家，熟悉nGQL的专家，请仿照所给的例子帮我直接生成数据，不需要多余的废话。
        所生成的Query和对应的GQL不要超出所给的最后一个SubSchema的范围，subSchema中所有的Nodes和Relations都要在GQL中体现。例子中的
        SubSchema:表示对应的query和gql涉及到的图整个Schema的部分subschema，其中Nodes是所有实体，Relations是所有关系,properties表示属性集合,properties结合中的（）中的第一个是属性名第二个是变量类型,#后面的文字是其中文注释。
        Type:表示生成的query和gql对应的类型。Query:表示自然语言表示的问题。GQL：表示Query对应的图查询语句。
        其中Query和GQL中可能涉及实体名，时间，数字，字符串等，用特殊字符代替,实体名中属于的stock用[s]代替，chairman用[c]代替，stockholder用[h]代替，trade用[t]代替，public_offering_fund用[p]代替，fund_manager用[f]代替，industry用[i]代替。
        时间用[d]代替,数字用[m]代替,字符串[e]代替。
查询链路：%s

限制:  如果所给的SubSchema满足的话尽量每个Type生成一条数据，如果不满足某个type的条件，就直接不用生成该Type的数据，不需要多余的废话。
      查询链路描述了查询路径中涉及的实体和关系。请确保生成的GQL查询严格按照提供的查询链路。
      请注意nGQL中使用的变量名.实体名.属性名，比如s.stock.name在，而且所有的条件过滤都是使用 '==',比如s.stock.name=='[s]'.
      

例子：
%s
    ''' % (chain, get_random_example_prompt())

    return instruction + "\n" + "SubSchema:" + schema



# if __name__ == '__main__':
#     get_example_prompt()
