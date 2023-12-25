
import re
import json
import time
from database import init_db
from embedding import process_embedding
from utils import *
from search_dev.schema import get_schema_from_json
from graph_database import *


# 判断用户意图（纯聊天？）
# 输入：图谱的结构
# 输出：智能判断使用哪种查询方式

# 判断：纯聊天还是查询

index = init_db()

template1 = """
现在有一个组织知识库中的聊天机器人，它主要依靠语义在知识库中检索相关信息，回答用户的问题。这是现在的知识图数据库当前的ontology定义：

{}

用户会输入他想要查询的内容。根据以上知识图谱数据库的信息，你需要先理解用户的输入语句，并作查询策略的分类:
  a.不需要查询，只是简单聊天
  b.可以直接在知识图谱数据库中使用cypher语句精确查询。这要求你对要查询的实体和类型有很高的置信度，认为它们可以被精确匹配。否则，使用c策略
  c.需要在知识图谱数据库中语义匹配出相似的三元组后经过处理给出回答
    
{}输出查询策略类别。随后：
如果是a，请你扮演一个知识管理系统中的聊天机器人，给予用户解答和陪伴，用string格式额外给出回复;
如果是b，用string格式额外给出知识图谱的cypher查询语句;
如果是c，请你判断：有没有什么字段需要使用用户提供的值精确匹配检索？是否要检索节点关系？有什么字段的值是需要返回的？用json给我你的答案，格式为：
{{
  "match": {{
    "entities": {{
      <entity_type>: {{
        "properties": {{
          <property>:<value>
        }}
      }},
      ... (no need for empty value)
    }},
    "relations": [
      {{
          "s": <entity_type1>,
          "p": <relationship>,
          "o": <entity_type2>
      }},
      ...
    ]
  }},
  "return":{{
    <entity_type>:[<property>, ...],
    ...
  }}
}}
查询策略和额外内容以两个英文冒号分隔，例如：c::{{"match":{{ ... }}, "return": {{ ... }} }}
"""

# 
#

def get_answer(query):
    '''
    对外 API
    '''

    with open("search_dev/transformed_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    schema = get_schema_from_json(data)

    schema = get_ontology()
    
    answer = search(query, schema)
    return answer


def search(query, schema) -> str:
    intention, strategy = get_strategy(query, schema)
    if intention == "a":
        return strategy
    elif intention == "b":
        # 直接查询模式
        return graph_search(strategy)
    elif intention == "c":
        # 向量检索模式
        return vector_search(query, strategy)

def graph_search(text):
    res = exec_query(text)
    if len(res) == 0:
        return "对不起，没有查询到相关信息"
    return res

def vector_search(query, strategy):
    contexts = get_contexts(query, strategy)
    system_str = "请你扮演一个知识管理系统中的聊天机器人，根据这些从知识库中检索出来的信息条目，简洁清晰地回答用户的任何问题。" + "\n\n".join(contexts)
    answer = gpt4_api(system_str, [construct_user(query)])
    return answer

def get_contexts(query, strategy):
    filter = {}
    try:
        if strategy is not None:
            nodes = strategy["match"]["entities"]
            # relations = strategy["match"]["relations"]
            ret = strategy["return"]

            # TODO 还是可能有误判，如果筛选后没有结果，去掉filter再查
            feature_list = [] # 可能会有误判，用或的关系避免都筛掉
            for node_type, properties_dict in nodes.items():
                for property, value in properties_dict["properties"].items():
                    feature_list.append({property: value})
            filter["$or"] = feature_list
            print("filter: ", filter)
    except:
        pass

    embedding = process_embedding(query, 2)
    results = index.query(
        top_k=10, 
        vector=embedding,
        include_metadata=True,
        filter=filter
    )
    if(len(results["matches"]) == 0):
        print("Didn't find any results, try again without filter")
        results = index.query(
            top_k=10, 
            vector=embedding,
            include_metadata=True,
        )
    print(results["matches"])
    contexts = [str(item['metadata']) for item in results['matches']]
    
    return contexts


def get_strategy(query, schema, reasoning=True):
    sys_prompt = template1.format(schema, "简短分析一下，并" if reasoning else "")
    raw_answer = gpt4_api(sys_prompt, [construct_user("你好"), construct_assistant("a::你好，需要查询什么信息？"), construct_user(query)])
    # print("raw_answer: ", raw_answer)
    # 贪婪匹配开头为"need_query"的json
    intention = raw_answer.split("::")[0][-1] # 取最后一个字符
    raw_strategy = raw_answer.split("::")[1]
    strategy = raw_strategy

    pattern = r'{\s*"match":.*}'
    match = re.search(pattern, raw_strategy, re.S)
    if match:
        json_str = match.group()
        try:
            print(json_str)
            strategy = json.loads(json_str)
            print("Strategy: ", strategy)
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败：{e}")
    else:
        print("未找到匹配json")
        
    return intention, strategy

# def gen_final_prompt(query):
#     prompt = ""
#     return prompt

if __name__ == "__main__":
    # print(get_answer("单号是1858-2的吸尘器定了多少箱，谁发的货？"))
    print(get_answer("吸尘器有哪些"))
