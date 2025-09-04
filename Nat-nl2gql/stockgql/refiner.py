from util import *
from LLM_utils import *

prompt = '''
Instruction:
Please act as an expert in graph databases, with specialized expertise in nGQL. Note the format for variable names, 
entity names, and attribute names used in nGQL, such as s.stock.name. Also, ensure that all conditional filters use ==, 
for example, s.stock.name == '[s]'. A prior attempt to execute a query did not produce the expected results, either due to execution errors or because the returned output was empty or incorrect.
Your task is to analyze the issue using the provided related schema of query and the details of the failed execution. 
Based on this analysis, you should offer a corrected version of the nGQL. 

Procedure:
1. Analyze Query Requirements:
- Question: Consider what information the query is supposed to retrieve.
- Related Schema: Examine the related schema to understand the graph database structure.
- nGQL: Review the nGQL query that was previously executed and led to an error or incorrect result.
- Error: Analyze the outcome of the executed query to identify why it failed (e.g., AssertionError).
2. Determine whether the Related Schema is correct.
- Based on the above information, first determine whether the extracted related schema is correct.
- If related schema is not correct, directly output "Related Schema Error".
- If related schema is correct, modify the nGQL query to address the identified issues, ensuring it correctly fetches the
requested data according to the graph database schema and query requirements.

Output Format:
Based on whether the determined Related Schema is correct, output either your corrected query or "Related Schema Error".
Directly output the result, without additional explanation. Directly output the result, without additional explanation.

======== Your task ========
Question:
{%s}
Related Schema:
{%s}
nGQL:
{%s}
Result:
{%s}
Error:
{%s}
Output:

'''

schema = read_json_data("../../data/schema.json")
schema_dic_en = schema["schema_dic_en"]
schema_dic_cn = schema["schema_dic_cn"]


def schema_relative_chinese(related_schema):
    tags = related_schema['nodes']
    edges = related_schema['edges']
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


def refine():
    test_datas = read_json_data("../../data/final_data/test.json")
    error_datas = read_json_data("../../evaluate/EX_results/error.json")
    test_dct = {}
    for data in test_datas:
        test_dct[data['Qid']] = data

    for data in error_datas:
        qid = int(data["Qid"])
        nGQL = data["GQL"]
        error = data["Error"]
        test_data = test_dct[qid]
        question = test_data['Query']
        schema_relative = schema_relative_chinese(test_data['SubSchema_predict'])
        result = {}

        prompt_new = prompt % (question, schema_relative, nGQL, result, error)
        print(prompt_new)
        res = get_llm_result_deepbricks(prompt_new).replace("nGQL: ", "").replace("nGQL", "").replace("```",
                                                                                                      "").replace("\n",
                                                                                                                  " ").strip()

        print(res)

    pass


refine

if __name__ == '__main__':
    refine()
