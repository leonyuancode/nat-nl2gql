import json
import os
import sys

current_directory = os.path.dirname(os.path.realpath(__file__))
sys.path.append(current_directory)


def trans_dict(dict):
    values = []
    for key, value in dict.items():
        values.append(sorted(value))
    return values


def evaluat_ex(gold, pre):
    '''
    EM-evaluation for cypher
    :param gold: result1(dict) for cypher1
    :param pre: result2(dict) for cypher2
    :return: evaluation_result
    '''
    gold_list = trans_dict(gold)
    pre_list = trans_dict(pre)
    # it is considered correct as long as all content in 'gold' is contained in 'pre'.
    if not all(elem in pre_list for elem in gold_list) or not all(elem in gold_list for elem in pre_list):
        return False
    return True


if __name__ == '__main__':
    evaluat_ex()