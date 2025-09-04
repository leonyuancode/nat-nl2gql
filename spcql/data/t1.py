from util import read_json_data, write_json_file

datasets = read_json_data('train.json')
i = 1
new_datasets = []
for dataset in datasets:
    new_datasets.append({"Qid": i, "query": dataset["query"], "cypher": dataset["cypher"], "answer": dataset["answer"]})
    i += 1
write_json_file('train.json', new_datasets)
