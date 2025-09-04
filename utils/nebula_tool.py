import json
import random
import re

from utils import *
from nebula3.data.DataObject import ValueWrapper, DateWrapper, Null
from nebula3.gclient.net import ConnectionPool
from nebula3.Config import Config
from typing import Dict
import pandas as pd
import prettytable
from nebula3.data.DataObject import Value, ValueWrapper
from nebula3.data.ResultSet import ResultSet


################################
#     Method 1 (Recommended)   #
################################
def result_to_df(result: ResultSet) -> pd.DataFrame:
    """
    build list for each column, and transform to dataframe
    """
    assert result.is_succeeded()
    columns = result.keys()
    d: Dict[str, list] = {}
    for col_num in range(result.col_size()):
        col_name = columns[col_num]
        col_list = result.column_values(col_name)
        d[col_name] = [x.cast() for x in col_list]
    return pd.DataFrame.from_dict(d, columns=columns)


################################
#     Method 2   (Customize)   #
################################
cast_as = {
    Value.NVAL: "as_null",
    Value.__EMPTY__: "as_empty",
    Value.BVAL: "as_bool",
    Value.IVAL: "as_int",
    Value.FVAL: "as_double",
    Value.SVAL: "as_string",
    Value.LVAL: "as_list",
    Value.UVAL: "as_set",
    Value.MVAL: "as_map",
    Value.TVAL: "as_time",
    Value.DVAL: "as_date",
    Value.DTVAL: "as_datetime",
    Value.VVAL: "as_node",
    Value.EVAL: "as_relationship",
    Value.PVAL: "as_path",
    Value.GGVAL: "as_geography",
    Value.DUVAL: "as_duration",
}


def customized_cast_with_dict(val: ValueWrapper):
    _type = val._value.getType()
    method = cast_as.get(_type)
    if method is not None:
        return getattr(val, method, lambda *args, **kwargs: None)()
    raise KeyError("No such key: {}".format(_type))


def print_resp(resp: ResultSet):
    assert resp.is_succeeded()
    output_table = prettytable.PrettyTable()
    output_table.field_names = resp.keys()
    for recode in resp:
        value_list = []
        for col in recode:
            val = customized_cast_with_dict(col)
            value_list.append(val)
        output_table.add_row(value_list)
    print(output_table)


def format_results(resp):
    """
    格式化输出
    :param resp: 数据库执行后的响应数据
    :return: n*m的表格，包含表头
    """

    ks = resp.keys()
    properties_list = []
    values_list = []

    assert resp.is_succeeded()

    result_dict = {}

    # 将“s.stock的列为字典”这类情况下的属性提出
    ks_num = 0
    if resp.row_size() > 0:
        for col in resp.row_values(0):
            val = customized_cast_with_dict(col)
            if type(val) == dict:
                for k, v in val.items():
                    properties_list.append(ks[ks_num] + "." + k)
                    result_dict[ks[ks_num] + "." + k] = []
                ks_num += 1
            else:
                properties_list.append(ks[ks_num])
                result_dict[ks[ks_num]] = []
                ks_num += 1
    else:
        properties_list = ks

    # print(result_dict)

    for recode in resp:
        value_list = []
        ks_num = 0
        for col in recode:
            val = customized_cast_with_dict(col)
            # 若值为字典，则分别提出再添加到列表
            if type(val) == dict:
                for k, v in val.items():
                    if (isinstance(v, ValueWrapper) and not v.is_string()) or isinstance(v, DateWrapper):
                        v = str(v)
                    value_list.append(v)
                    result_dict[ks[ks_num] + "." + k].append(v)
                ks_num += 1
            # 值为正常的单个值，直接添加到列表
            else:
                if (isinstance(val, ValueWrapper) and not val.is_string()) or isinstance(val, DateWrapper):
                    val = str(val)
                if isinstance(val, Null):
                    val = ''
                value_list.append(val)
                result_dict[ks[ks_num]].append(val)
                ks_num += 1
        values_list.append(value_list)
    return result_dict


def connect_graph():
    max_connection_pool_size = 300

    with open('/Users/admin/python/programs/NL2GQL/config/nebula.json', 'r') as f:
        data = json.load(f)
        ip = data["ip"]
        port = data["port"]
        username = data["username"]
        password = data["password"]

    config = Config()
    config.max_connection_pool_size = max_connection_pool_size
    connection_pool = ConnectionPool()
    assert connection_pool.init([(ip, port)], config)
    return connection_pool


connection_pool = connect_graph()


def get_connection_pool():
    return connection_pool


def close_connection():
    """
    关闭 Nebula graph 连接池。
    """
    connection_pool.close()


def execute_cypher(statement):
    """
    执行 cypher 语句，并返回结果。
    :param:
        statement ('string'):
            cypher 语句。
            example: "match (n:stock) where n.stock.name=='stock_name_0' return n"
    :return:
        response ('ResultSet'):
            返回结果，能够被 ".utils.format_response.print_resp" 解析。
    """
    client = None
    try:
        client = connection_pool.get_session("root", "nebula")
        assert client is not None

        url = "use stockKGQA;"
        resp = client.execute(url + statement)
        assert resp.is_succeeded(), resp.error_msg()
        result = format_results(resp)
        return result

    except Exception as x:
        # print("error", statement)
        print(x)
        import traceback
        print("traceback:", traceback.format_exc())

        return None
    finally:
        if client is not None:
            client.release()


def execute_cypher_error(statement):
    """
    执行 cypher 语句，并返回结果。
    :param:
        statement ('string'):
            cypher 语句。
            example: "match (n:stock) where n.stock.name=='stock_name_0' return n"
    :return:
        response ('ResultSet'):
            返回结果，能够被 ".utils.format_response.print_resp" 解析。
    """
    client = None
    try:
        client = connection_pool.get_session("root", "nebula")
        assert client is not None

        url = "use stockKGQA;"
        resp = client.execute(url + statement)
        assert resp.is_succeeded(), resp.error_msg()
        result = format_results(resp)
        return True, result

    except Exception as x:
        # print("error", statement)
        print(x)
        import traceback
        print("traceback:", traceback.format_exc())

        return False, x
    finally:
        if client is not None:
            client.release()


if __name__ == '__main__':
    # test_examples()
    cypher = "MATCH   (:public_offering_fund)-[:hold]->(:stock)-[:associate]->(:industry{name:'汽车零部件'}) RETURN  public_offering_fund.name"
    # print(cypher)
    resp = execute_cypher(cypher)
    print(resp)
    for result in list(resp.values())[0]:
        print(result)
    pass
