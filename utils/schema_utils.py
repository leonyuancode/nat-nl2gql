import json
import re
from utils import *

mask_words = {"stock": "s",
              "chairman": "c",
              "stockholder": "h",
              "trade": "t",
              "public_offering_fund": "p",
              "fund_manager": "f",
              "industry": "i"
              }

def get_tags_from_gql(cypher):
    # return list(set(re.findall(r'\([^)]*:(\w+)\)', cypher)))
    return list(set(re.findall(r'\(\w+:(\w+)', cypher)))

def get_edge_from_gql(cypher):
    pattern = r'\[.*?:(\w+)\]'
    return list(set(re.findall(pattern, cypher)))


