import json

import requests
from openai import OpenAI

def get_glm4_result(prompt):
    api_url = "http://127.0.0.1:62005/v1/chat/completions"
    # 定义请求的头信息和数据
    headers = {
        "Content-Type": "application/json"
    }

    data = {
        "model": "glm-4-9b-chat",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ]
    }

    # 发送POST请求
    response = requests.post(api_url, headers=headers, data=json.dumps(data))
    answer = ""
    if response.status_code == 200:
        response_data = response.json()

        # 提取并打印生成的回答
        answer = response_data.get('choices', [{}])[0].get('message', {}).get('content', '')
    else:
        print("Error:", response.status_code, response.text)

    return answer


def get_qwen2_result(prompt):
    api_url = "http://127.0.0.1:62005/v1/chat/completions"
    # 定义请求的头信息和数据
    headers = {
        "Content-Type": "application/json"
    }

    data = {
        "model": "Qwen2.5-14B-Instruct",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ]
    }

    # 发送POST请求
    response = requests.post(api_url, headers=headers, data=json.dumps(data))
    answer = ""
    if response.status_code == 200:
        response_data = response.json()

        # 提取并打印生成的回答
        answer = response_data.get('choices', [{}])[0].get('message', {}).get('content', '')
    else:
        print("Error:", response.status_code, response.text)

    return answer


def get_llm_result_deepbricks(prompt):
    API_KEY = "sk-DugK9UFceHwbIk9MctDiowcMJacznc7yRcpZRJFexCYRHr03"
    BASE_URL = "https://api.deepbricks.ai/v1/"

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    completion = client.chat.completions.create(
        model="gpt-4o-2024-08-06",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return completion.choices[0].message.content


def get_llm_result_deepbricks2(prompt):
    API_KEY = "sk-ixV8A3RtCMh4nOMaSMB9jR2UgHoVKmgvOGLPYxacmpEkpsVb"
    BASE_URL = "https://api.deepbricks.ai/v1/"

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    completion = client.chat.completions.create(
        model="gpt-4o-2024-08-06",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        stream=True
    )

    return completion.choices[0].message.content

def get_llm_result_deepbricks_3_5(prompt):
    API_KEY = "sk-ixV8A3RtCMh4nOMaSMB9jR2UgHoVKmgvOGLPYxacmpEkpsVb"
    BASE_URL = "https://api.deepbricks.ai/v1/"

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    completion = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return completion.choices[0].message.content


def get_llm_result_openrouter(prompt):
    from openai import OpenAI
    from os import getenv

    # gets API Key from environment variable OPENAI_API_KEY
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key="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",
    )

    completion = client.chat.completions.create(
        extra_headers={
            "HTTP-Referer": "",  # Optional, for including your app on openrouter.ai rankings.
            "X-Title": "",  # Optional. Shows in rankings on openrouter.ai.
        },
        model="openai/gpt-4-turbo",
        messages=[
            {
                "role": "user",
                "content": prompt,
            },
        ],
    )
    return completion.choices[0].message.content

if __name__ == "__main__":
    prompt='''
你是一位精通NebulaGraph的专家，下面给定的知识图谱的Schema和问题以及对应的nGQL查询语句，请帮我使用解析，推理过程，推理结果(下面所给的nGQL查询语句)的三段式的方式写出根据问题和Schema推理得到nGQL查询语句的过程。
schema 如下：
---
"Nodes": {{'tag': 'public_offering_fund'#公募基金, 'properties': [('code', 'string')#基金代码, ('name', 'string')#基金名称, ('sales_status', 'string')#销售状态, ('management_fee', 'float')#管理费, ('scale', 'float')#最新规模, ('subscription_start_time', 'datetime')#认购开始时间, ('subscription_end_time', 'datetime')#认购结束时间, ('net_worth', 'float')#净值]},{'tag': 'stock'#股票, 'properties': [('code', 'string')#股票代码, ('name', 'string')#股票名称, ('chinese_spelling', 'string')#股票名称拼音, ('registered_capital', 'float')#注册资本, ('listed_sector', 'string')#上市板块, ('establishment_date', 'date')#成立日期, ('province', 'string')#省份]},{'tag': 'trade'#行业, 'properties': [('code', 'string')#行业代码, ('name', 'string')#行业名称]},{'tag': 'trade_data'#行业数据, 'properties': [('date', 'date')#时间, ('opening_price', 'float')#开盘价, ('closing_price', 'float')#收盘价, ('maximum_price', 'float')#最高价, ('minimum_price', 'float')#最低价, ('range', 'float')#涨跌幅]}}, "Relations": {{'edge': 'belong_to'#属于, 'start_tag':'stock'#股票,'end_tag':'trade'#行业,'properties': []},{'edge': 'has_trade_data'#有行业数据,'start_tag':'trade'#行业,'end_tag':'trade_data'#行业数据, 'properties': []},{'edge': 'hold'#持有,'start_tag':'public_offering_fund'#基金,'end_tag':'stock'#股票, 'properties': ['position_ratio'#持仓比例,'position_amount'#持仓金额]}}
---
问题如下：
---
基金大摩优质信价纯债A在2023/11/30所持股票所属行业的收盘价是多少？
---
nGQL查询语句如下：
MATCH (p:public_offering_fund{name:'大摩优质信价纯债A'})-[:hold]->(s:stock)-[:belong_to]->(t:trade)-[:has_trade_data]->(td:trade_data{date: date('2023-11-30')}) RETURN td.trade_data.closing_price
---
推理过程:
    '''
    result=get_llm_result_deepbricks(prompt)
    print(result)
    pass