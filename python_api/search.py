
import re
import json
import time
from database import init_db
from embedding import process_embedding
from utils import *
from search_dev.schema import get_schema_from_json


# 判断用户意图（纯聊天？）
# 输入：图谱的结构
# 输出：智能判断使用哪种查询方式

# 判断：纯聊天还是查询

index = init_db()

def search(query, schema) -> str:
    """
    pinecone查询返回的数据格式如下:
    {
        'matches': [
            {
                'id': '82568d95b4bbe32662719c2dbdd8e698',
                'metadata': {
                    'data': 'ORIGINAL_DATA',
                    'file_name': 'FILE_NAME',
                    'sheet_name': 'SHEET_NAME'
                },
                'score': 0.999999881,
                'values': []
            }
        ],
        'namespace': ''
    }
    """

    strategy = get_strategy(query, schema)

    if strategy is None or "need_query" not in strategy or strategy["need_query"]: # 短路求值，默认检索模式
        contexts = get_contexts(query, strategy)
        system_str = "请你扮演一个知识管理系统中的聊天机器人，根据这些从知识库中检索出来的信息条目，简洁清晰地回答用户的任何问题。" + "\n\n".join(contexts)
        
    else: # 聊天模式
        system_str = "请你扮演一个知识管理系统中的聊天机器人，给予用户解答和陪伴。"
    print("system_str: ", system_str)
    answer = gpt4_api(system_str, [construct_user(query)])
    return answer

def get_contexts(query, strategy):
    filter = {}
    if strategy is not None:
        nodes = strategy["match"]["nodes"]
        # relations = strategy["match"]["relations"]
        ret = strategy["return"]

        
        feature_list = [] # 可能会有误判，用或的关系避免都筛掉
        for node_type, properties_dict in nodes.items():
            for property, value in properties_dict["properties"].items():
                feature_list.append({property: value})
        filter["$or"] = feature_list
        print("filter: ", filter)

    embedding = process_embedding(query, 0)
    results = index.query(
        top_k=10, 
        vector=embedding,
        include_metadata=True,
        filter=filter
    )
    print("Results", results)
    contexts = [str(item['metadata']) for item in results['matches']]
    
    return contexts


def get_strategy(query, schema, reasoning=True):
    sys_prompt = template1.format(schema, "简短分析一下，并" if reasoning else "")
    raw_answer = gpt4_api(sys_prompt, [construct_user(query)])
    print("raw_answer: ", raw_answer)
    # 贪婪匹配开头为"need_query"的json
    pattern = r'{\s*"need_query":.*}'
    match = re.search(pattern, raw_answer, re.S)
    if match:
        json_str = match.group()
        try:
            strategy = json.loads(json_str)
            print("Strategy: ", strategy)
            return strategy
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败：{e}")
    else:
        print("未找到匹配的 JSON 对象")
    return None

# def gen_final_prompt(query):
#     prompt = ""
#     return prompt


def get_answer(query):
    '''
    对外 API
    '''
    with open("search_dev/transformed_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    schema = get_schema_from_json(data)
    
    answer = search(query, schema)
    return answer



template1 = """
现在有一个组织知识库中的聊天机器人，它主要依靠语义在知识库中检索相关信息，回答用户的问题。这是现在的知识图数据库当前的schema定义：

{}

用户会说出他要查询的内容。请你判断，用户是否需要机器人去图数据库中检索信息？如果需要，有没有什么字段需要使用用户提供的值精确匹配检索？是否要检索节点关系？有什么字段的值是需要返回的？

{}用json给我你的答案，格式为：
{{"need_query": false}} 
或者
{{
  "need_query": true,
  "match":{{
    "nodes":{{
      <node_type>:{{
        "properties":{{
          <property>:<value>
        }}
      }},
      ... (no need for empty value)
    }},
    "relations": ["node1-[<relationship>]->node2", ...]
  }},
  "return":{{
    <node_type>:[<property>, ...],
    ...
  }}
}}
"""


if __name__ == "__main__":
    # 测试接口
    query = "生产单号为1637-2的，发货多少台"
    embedding = process_embedding(query, 0)

    results = index.query(
        top_k=10, 
        vector=embedding,
        include_metadata=True,
        filter={"生产单号": "1637-2"}
    )
    print(results)
    