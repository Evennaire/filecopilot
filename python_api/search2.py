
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

# 先不支持聊天
template1 = """
现在有一个组织知识库中的聊天机器人，它主要依靠语义在知识库中检索相关信息，回答用户的问题。这是现在的知识图数据库当前的ontology定义：

{}

用户会输入他想要查询的内容。根据以上知识图谱数据库的信息，我们需要去一个存储三元组的向量数据库进行预检索。
请你判断：有没有什么字段需要使用用户提供的值精确匹配检索？是否要检索节点关系？有什么字段的值是需要返回的？用json给我你的答案，格式为：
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
"""

template1b = """一个组织的知识存储在一个图数据库中。同时，为了便于语义检索，知识库中的每一个三元组也被存储在一个向量数据库中。
现在有一个聊天机器人，它会在数据库中检索相关信息后，回答用户的问题。这是现在的知识图数据库当前的ontology定义：

{}

我们设计了三步的检索流程：
1. 在向量数据库中检索一些三元组信息
2. 参考这些三元组信息，生成cypher查询语句，在图数据库执行精确查询
3. 整合1和2的结果，作为最终的回答

用户会输入他想要查询的内容。根据用户输入和知识图谱的ontology，请你{}回答查询哪些三元组可能对回答问题有帮助，用json给我你的答案，未知的元素用"..."代替，格式为：

{{
    "triples": [
        {{
            "s": <entity_name>,
            "p": <relationship_name/property_name>,
            "o": <entity_name2/property_value>
        }},
        ...
    ]
}}
"""

template2 = """现在有一个组织知识库中的聊天机器人，它主要依靠语义在知识库中检索相关信息，回答用户的问题。这是现在的知识图数据库当前的ontology定义：

{}

用户会输入他想要查询的内容。我们已经在向量数据库中预检索了一些向量数据，供后续检索参考：

{}

假设现在这个问题可以在知识图谱数据库中使用cypher语句精确查询，请你给出知识图谱的cypher查询语句。遵守下列规则进行回答：
1. ontology已经展示了完整的图结构，不要另外使用未提供的节点、关系和属性
2. 属性名以图数据库ontology为准，属性值以向量数据为准
3. CQL语句中，属性名要用`符号包裹
4. 判断一下是否需要通过关系间接查询
5. 用json给出CQL查询语句，格式为：{{"CQL": <cypher_query>}}
"""
# 还是总是把发货联系单xlsx 改成 发货联系单.xlsx

template3 = """请你扮演一个知识管理系统中的聊天机器人，根据这些从知识库中检索出来的信息条目，简洁清晰地回答用户的任何问题。

向量数据库检索到的信息条目为：
{}
图数据库的检索语句为：
{}
图数据库的检索结果为：
{}
"""

def get_answer2(query):
    '''
    对外 API
    '''
    # with open("search_dev/transformed_data.json", "r", encoding="utf-8") as f:
    #     data = json.load(f)
    # schema = get_schema_from_json(data)

    schema = get_ontology()
    
    answer = search(query, schema)
    return answer


def search(query, schema) -> str:
    start_time = time.time()
    # STEP 1.1: 识别带查询三元组
    strategy = get_strategy(query, schema)
    start_time = log_step_time(start_time, "get_strategy")

    # STEP 1.2: 查询向量数据库
    contexts, context_contents = get_contexts(query, strategy)
    start_time = log_step_time(start_time, "get_contexts")
    # STEP 2.1: 生成CQL
    CQL = generate_CQL(query, schema, contexts)
    start_time = log_step_time(start_time, "generate_CQL")

    # STEP 2.2: 查询图数据库
    # graph_answer = graph_search(query, schema, strategy)
    if CQL is None:
        graph_answer = "未生成CQL"
    graph_answer = exec_query(CQL)
    if len(graph_answer) == 0:
        graph_answer = "对不起，没有查询到相关信息"

    print("graph_answer: ", graph_answer)
    start_time = log_step_time(start_time, "graph_search")

    # STEP 3: 总结得到最终答案
    # template3 需要contexts, CQL, graph_answer
    system_str = template3.format(context_contents, CQL, graph_answer)               # TODO TODO Use GPT to generate the final answer，需要把中间过程都在search函数中展开

    answer = turbo_api(system_str, [construct_user(query)], "gpt-3.5-turbo-1106")
    start_time = log_step_time(start_time, "get final answer")
    return answer
    # return "图数据库检索结果：" + str(graph_answer)


def generate_CQL(query, schema, contexts):
    sys_prompt = template2.format(schema, contexts)
    raw_answer = gpt4_api(sys_prompt, [construct_user("你好"), construct_assistant("你好，需要查询什么信息？"), construct_user(query)])
    CQL = extract_json_key(raw_answer, r'{\s*"CQL":.*}')
    try:
        return CQL["CQL"]
    except:
        print("Cannot find CQL")
        return CQL
    

# def graph_search(query, schema, strategy):
#     CQL = generate_CQL(query, schema, strategy)
#     if CQL is None:
#         return "未生成CQL"
    

#     res = exec_query(CQL)
#     if len(res) == 0:
#         return "对不起，没有查询到相关信息"
#     return res

# def vector_search(query, strategy):
#     contexts = get_contexts(query, strategy)
#     system_str = "请你扮演一个知识管理系统中的聊天机器人，根据这些从知识库中检索出来的信息条目，简洁清晰地回答用户的任何问题。" + "\n\n".join(contexts)
#     answer = gpt4_api(system_str, [construct_user(query)])
#     return answer

# def get_contexts(query, strategy):
#     filter = {}
#     try:
#         if strategy is not None:
#             nodes = strategy["match"]["entities"]
#             # relations = strategy["match"]["relations"]
#             ret = strategy["return"]

#             # TODO 还是可能有误判，如果筛选后没有结果，去掉filter再查
#             feature_list = [] # 可能会有误判，用或的关系避免都筛掉
#             for node_type, properties_dict in nodes.items():
#                 for property, value in properties_dict["properties"].items():
#                     feature_list.append({property: value})
#             filter["$or"] = feature_list
#             print("filter: ", filter)
#     except:
#         pass

#     embedding = process_embedding(query, 2)
#     results = index.query(
#         top_k=6, 
#         vector=embedding,
#         include_metadata=True,
#         filter=filter
#     )
#     if(len(results["matches"]) == 0):
#         print("Didn't find any results, try again without filter")
#         results = index.query(
#             top_k=6, 
#             vector=embedding,
#             include_metadata=True,
#         )
#     print(results["matches"])
#     contexts = [(item['metadata']) for item in results['matches']]
    
#     return contexts

def get_contexts(query, strategy):
    def query_pinecone(text, top_k=8):
        embedding = process_embedding(text, 2)
        results = index.query(
            top_k=top_k, 
            vector=embedding,
            include_metadata=True,
        )
        return results["matches"]
    # filter = {}
    try:
        if strategy is not None:
            triples = strategy["triples"]
    except:
        pass
    
    results = query_pinecone(query, 5)
    contexts = [str(item['metadata']) for item in results]
    # 只要metadata中的content
    context_contents = [item['metadata']['content'] for item in results]
    top_k = min(8, 16 // len(triples)) # 控制总结果数不要太多
    for triple in triples:
        # embedding = process_embedding(query, 2)
        try:
            triple_str = f"[{triple['s']}, {triple['p']}, {triple['o']}]"
        except:
            triple_str = str(triple)
        results = query_pinecone(triple_str, top_k)


        print("results: ", results)
        new_contexts = [str(item['metadata']) for item in results]
        new_context_contents = [item['metadata']['content'] for item in results]
        contexts += new_contexts
        context_contents += new_context_contents
    # 用set去重
    print("Number of contexts before deduplication: ", len(contexts))
    contexts = list(set(contexts))
    print("Number of contexts after deduplication: ", len(contexts))

    context_contents = list(set(context_contents))
    # if(len(results["matches"]) == 0):
    #     print("Didn't find any results, try again without filter")
    #     results = index.query(
    #         top_k=6, 
    #         vector=embedding,
    #         include_metadata=True,
    #     )
    # 返回字符串
    contexts = "\n".join(contexts)
    context_contents = "\n".join(context_contents)
    return contexts, context_contents



def get_strategy(query, schema, reasoning=False):
    sys_prompt = template1b.format(schema, "简短分析一下，并" if reasoning else "不输出额外内容，直接")
    raw_strategy = gpt4_api(sys_prompt, [construct_user("你好"), construct_assistant("你好，需要查询什么信息？"), construct_user(query)])
    # print("raw_answer: ", raw_answer)
    # 贪婪匹配开头为"need_query"的json

    pattern = r'{\s*"triples":.*}'  # 这里注意，要triples还是match
    match = extract_json_key(raw_strategy, pattern)
    if match:
        strategy = match
    else:
        strategy = raw_strategy
        
    return strategy

def log_step_time(start_time, step_name):
    print(f"[Time Used]: [{step_name}] {time.time() - start_time}s")
    return time.time()

def extract_json_key(raw_str, pattern):
    match = re.search(pattern, raw_str, re.S)
    if match:
        json_str = match.group()
        try:
            print(json_str)
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败：{e}")
    else:
        print("未找到匹配json")
    return None


if __name__ == "__main__":
    start_time = time.time()
    #  单号是1858-2的吸尘器定了多少箱，谁发的货？
    # print(get_answer2("查一下表格“发货联系单xlsx”的货物信息，我想知道编号是1858-2的吸尘器的数量"))
    print(get_answer2("查一下在杨某审批的表格里，型号编号是WS642AE的吸尘器的重量"))
    print("[Total Time Used]: ", time.time() - start_time, "s")
