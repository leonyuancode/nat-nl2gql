import ast

from util import *
from schema_utils import *

schema_en = read_json_data("data/schema.json")["schema_dic"]
schema_cn = read_json_data("data/schema.json")["schema_dic_cn"]


# print(schema )

def subschema_extract_0_hop():
    lst = []
    for node in schema_en["Nodes"]:
        lst.append(node)
    write_txt("data/schema_data/subschema_0_hop.txt", lst)


def subschema_extract_1_hop():
    lst = []
    for k, v in schema_en["Relations"].items():
        data = str_to_dict(v)
        lst.append(" ".join([data["start_tag"], k, data["end_tag"]]))
    write_txt("data/schema_data/subschema_1_hop.txt", lst)


def subschema_extract_2_hop():
    triples = []
    for k, v in schema_en["Relations"].items():
        data = str_to_dict(v)
        triples.append(([data["start_tag"], k, data["end_tag"]]))

    from collections import defaultdict

    head_to_tail = defaultdict(list)
    for head, relation, tail in triples:
        head_to_tail[head].append((relation, tail))

    # 找到所有2-hop路径
    two_hop_paths = []

    for head in head_to_tail:
        for rel1, mid in head_to_tail[head]:
            if mid in head_to_tail:
                for rel2, tail in head_to_tail[mid]:
                    two_hop_paths.append(" ".join([head, rel1, mid, rel2, tail]))
    write_txt("data/schema_data/subschema_2_hop.txt", two_hop_paths)


def subschema_extract_3_hop():
    triples = []
    for k, v in schema_en["Relations"].items():
        data = str_to_dict(v)
        triples.append(([data["start_tag"], k, data["end_tag"]]))

    from collections import defaultdict

    head_to_tail = defaultdict(list)
    for head, relation, tail in triples:
        head_to_tail[head].append((relation, tail))

    # 找到所有3-hop路径
    three_hop_paths = []

    for head in head_to_tail:
        for rel1, mid1 in head_to_tail[head]:
            if mid1 in head_to_tail:
                for rel2, mid2 in head_to_tail[mid1]:
                    if mid2 in head_to_tail:
                        for rel3, tail in head_to_tail[mid2]:
                            three_hop_paths.append(" ".join([head, rel1, mid1, rel2, mid2, rel3, tail]))

    write_txt("data/schema_data/subschema_3_hop.txt", three_hop_paths)


def subschema_extract_4_hop():
    triples = []
    for k, v in schema_en["Relations"].items():
        data = str_to_dict(v)
        triples.append(([data["start_tag"], k, data["end_tag"]]))

    from collections import defaultdict

    head_to_tail = defaultdict(list)
    for head, relation, tail in triples:
        head_to_tail[head].append((relation, tail))

    # 找到所有4-hop路径
    four_hop_paths = []

    for head in head_to_tail:
        for rel1, mid1 in head_to_tail[head]:
            if mid1 in head_to_tail:
                for rel2, mid2 in head_to_tail[mid1]:
                    if mid2 in head_to_tail:
                        for rel3, mid3 in head_to_tail[mid2]:
                            if mid3 in head_to_tail:
                                for rel4, tail in head_to_tail[mid3]:
                                    four_hop_paths.append(
                                        " ".join([head, rel1, mid1, rel2, mid2, rel3, mid3, rel4, tail]))

    write_txt("data/schema_data/subschema_4_hop.txt", four_hop_paths)


def subschema_extract():
    # subschema_extract_0_hop()
    # subschema_extract_1_hop()
    # subschema_extract_2_hop()
    # subschema_extract_3_hop()
    subschema_extract_4_hop()

def fill_subschema():
    datas = read_json_data("./data/examples_cn.json")
    for data in datas:
        gql = data["GQL 模板"]
        tags = get_tags_from_gql(gql)
        edges = get_edge_from_gql(gql)
        subSchema = {}
        nodes_dct = {}
        edges_dct = {}
        for tag in tags:
            node_schema = schema_cn["Nodes"][tag]
            nodes_dct[tag] = node_schema
        for edge in edges:
            edge_schema = schema_cn["Relations"][edge]
            edges_dct[edge] = edge_schema
        subSchema["Nodes"] = nodes_dct
        subSchema["Relations"] = edges_dct
        data["SubSchema"] = json.dumps(subSchema,ensure_ascii=False)

    write_json_file("./data/examples_cn.json", datas)


if __name__ == "__main__":
    subschema_extract()
    # fill_subschema()
