
import re
import json
import time
from database import init_db
from embedding import process_embedding
from utils import *
from search_dev.schema import get_schema_from_json
from graph_database import *
from milvus import query_db
from db_manager import DBManager


# 判断用户意图（纯聊天？）
# 输入：图谱的结构
# 输出：智能判断使用哪种查询方式

# 判断：纯聊天还是查询

index = init_db()

# 先不支持聊天
# template1 = """
# 现在有一个组织知识库中的聊天机器人，它主要依靠语义在知识库中检索相关信息，回答用户的问题。这是现在的知识图数据库当前的ontology定义：

# {}

# 用户会输入他想要查询的内容。根据以上知识图谱数据库的信息，我们需要去一个存储三元组的向量数据库进行预检索。
# 请你判断：有没有什么字段需要使用用户提供的值精确匹配检索？是否要检索节点关系？有什么字段的值是需要返回的？用json给我你的答案，格式为：
# {{
#   "match": {{
#     "entities": {{
#       <entity_type>: {{
#         "properties": {{
#           <property>:<value>
#         }}
#       }},
#       ... (no need for empty value)
#     }},
#     "relations": [
#       {{
#           "s": <entity_type1>,
#           "p": <relationship>,
#           "o": <entity_type2>
#       }},
#       ...
#     ]
#   }},
#   "return":{{
#     <entity_type>:[<property>, ...],
#     ...
#   }}
# }}
# """

template1_qa = """一个组织的知识存储在一个图数据库中。同时，为了便于语义检索，知识库中的每一个三元组也被存储在一个向量数据库中。
现在有一个聊天机器人，它会在数据库中检索相关信息后，回答用户的问题。这是现在的知识图数据库当前的ontology定义：

{}

用户会输入他想要查询的内容。先请你进行用户意图的分类：
a.如果用户的问题是常识性问题或单纯聊天，无需查询数据库，那么请你直接给出回复，给予用户解答和陪伴。用json格式给出你的回答，格式为：
{{ "intention": "a", "response": <response> }}

b.如果用户的问题需要查询数据库。我们设计了三步的检索流程：
    1. 在向量数据库中检索一些三元组信息
    2. 参考这些三元组信息，生成cypher查询语句，在图数据库执行精确查询
    3. 整合1和2的结果，作为最终的回答
根据用户输入和知识图谱的ontology，请你{}回答查询哪些三元组可能对回答问题有帮助，未知的元素用也"..."代替。

用json给出你的答案，格式为：

{{
    "intention": "b",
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

template1_table = """一个组织的知识存储在一个图数据库中。同时，为了便于语义检索，知识库中的每一个三元组也被存储在一个向量数据库中。
现在有一个聊天机器人，它会在数据库中检索相关信息后，回答用户的问题。这是现在的知识图数据库当前的ontology定义：

{}

在向量数据库中，subjet和object使用它们的name表示，每种实体类型可能的name取值体现在了ontology中。
我们将在向量数据库中，根据语义向量相似度检索一些三元组信息。我们将要提取出这些三元组的subject和object的详细信息，再由GPT-4模型整合成最终的回答。
根据用户输入和知识图谱的ontology，请你{}告诉我，查询哪些三元组可能对回答问题有帮助，用json额外给出你的答案，未知的元素用"..."代替，格式为：

{{
    "triples": [
        {{
            "s": <name>,
            "p": <relationship/property_name>,
            "o": <name2/property_value>
        }},
        ...
    ]
}}
{}
三元组数量控制在5个以内，尽量简短。直接输出json，不要输出额外内容。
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
5. 直接用json给出CQL查询语句，格式为：{{"CQL": <cypher_query>}};如果有多条语句，以列表形式返回，格式为：{{"CQL": [<cypher_query1>, <cypher_query2>, ...]}}，不要输出额外内容，直接给出json即可。
""" # 暂时不输出额外内容，以减少时间，否则很容易超过20s


template3 = """请你扮演一个知识管理系统中的聊天机器人，根据这些从知识库中检索出来的信息条目，简洁清晰地回答用户的任何问题。

向量数据库检索到的条目为：
{}
{}
{}
请你用json格式返回答案和对应的来源条目的序号（可能有多个），格式为：{{"ans": <string>, "src": [<int>, <int>, ...]}}
"""

template_fill_table = """
为了便于语义检索，知识以三元组的形式被存储在一个向量数据库中。根据用户输入的检索问题，请参考额外知识，输出查询哪些三元组可能对回答问题有帮助，用json给出答案。其中，三元组只需要填充需要查询的关键词即可，其它可以留空。如需要查询关键词A、B和C，你只需要输出：{{"triples": [ {{ "s": A,"p": "", "o":"" }}, {{ "s": B,"p": "", "o":"" }}, {{ "s": C,"p": "", "o":"" }}]}}
可以参考的额外知识：
{}
三元组数量控制在5个以内，尽量简短。直接输出json，不要输出额外内容。
"""


def get_answer2(query, database_name):
    '''
    对外 API（问答）
    '''
    start_time = time.time()
    # with open("search_dev/transformed_data.json", "r", encoding="utf-8") as f:
    #     data = json.load(f)
    # schema = get_schema_from_json(data)
    # STEP 0: 读取schema
    # schema = get_ontology()
    start_time = log_step_time(start_time, "get_onotology")
    
    # # STEP 1.1: 识别带查询三元组
    # strategy = get_strategy(query, schema)
    # start_time = log_step_time(start_time, "get_strategy")

    # if "intention" in strategy and strategy["intention"] == "a":
    #     yield {'progress': 100, 'message': strategy["response"]} # 纯聊天
    #     return
    
    # yield {'progress': 20, 'message': 'STEP 1.1 识别待查询三元组 done', 'result': str(strategy)}

    
    # STEP 1.2: 查询向量数据库
    contexts, context_contents, contexts_with_metadatas = get_contexts(query, None, 10, database_name)
    print(context_contents)
    start_time = log_step_time(start_time, "get_contexts")
    yield {'progress': 40, 'message': 'STEP 1.2 查询向量数据库 done', 'result': str(context_contents)}

    # # STEP 2.1: 生成CQL
    # # CQL = generate_CQL(query, schema, contexts)
    # CQL = generate_CQL(query, schema, context_contents)
    # start_time = log_step_time(start_time, "generate_CQL")
    # yield {'progress': 60, 'message': 'STEP 2.1 生成CQL done', 'result': str(CQL)}

    # # STEP 2.2: 查询图数据库
    # # graph_answer = graph_search(query, schema, strategy)
    # if CQL is None:
    #     graph_answer = "未生成CQL"
    # graph_answer = exec_query(CQL)
    # if graph_answer == None or len(graph_answer) == 0:
    #     graph_answer = ""

    # print("graph_answer: ", graph_answer)
    # start_time = log_step_time(start_time, "graph_search")
    # yield {'progress': 80, 'message': 'STEP 2.2 查询图数据库 done', 'result': str(graph_answer)}
    graph_answer = ""
    CQL = ""

    # STEP 3: 总结得到最终答案
    # context_contents_full = []
    # entities_name = []
    # metadata_srcs = []
    # for context_with_metadata in contexts_with_metadatas:
    #     content = context_with_metadata['data']
    #     metadata = context_with_metadata['metadata']
    #     try:
    #         content_json = json.loads(content.replace("None", "\"None\"").replace("\'", "\""))
    #         if isinstance(content_json, (list)) and len(content_json) == 3:
    #             entity_name = content_json[0]
    #             subject_name = content_json[2]
    #             entities_name.append(entity_name)
    #             entities_name.append(subject_name)
    #         else:
    #             context_contents_full.append(" - " + content +  " （来源：" +  metadata['src_file_name'] + "）")
    #             metadata_srcs.append({'src_file_name': metadata['src_file_name'],
    #                                   'src_file_path': metadata['src_file_path'],
    #                                   'src_row': metadata['src_row'],
    #                                   'src_page': metadata['src_page']
    #                                   })
    #     except Exception as e:
    #         print(e)
    #         print("content is not json: "+ content)
    #         # 向量内容不是三元组，不含node
    #         context_contents_full.append(" - " +content+ " （来源：" +  metadata['src_file_name'] + "）")
    #         metadata_srcs.append({'src_file_name': metadata['src_file_name'],
    #                             'src_file_path': metadata['src_file_path'],
    #                             'src_row': metadata['src_row'],
    #                             'src_page': metadata['src_page']
    #                             })
    #         pass

    # nodes_info, srcs = get_entities_info(entities_name)
    # context_contents_full.extend(nodes_info) # node所有信息
    # metadata_srcs.extend(srcs)
    # context_contents_full = "\n".join(context_contents_full)
    # print(context_contents_full)
    # for src in metadata_srcs:
    #     print(src['src_file_name'])

    ids = []
    for context_with_metadata in contexts_with_metadatas:
        content = context_with_metadata['data']
        metadata = context_with_metadata['metadata']
        ids.append(metadata['id'])
    
    dataitems = []
    srcs = []
    for id in ids:
        dataitem = DBManager.get_data_by_id(id, database_name)
        dataitems.append(str(dataitem['content']['para']))
        srcs.append(dataitem['content']['src'])
    

    context_contents_full = "\n".join([f"[{i}] {para} (source: {src['src_file_name']})" for i, para, src in zip(range(len(dataitems)), dataitems, srcs)])

    print(context_contents_full)

    system_str = template3.format(context_contents_full, f"图数据库的检索语句为：{CQL}" if graph_answer != "" else "", f"图数据库的检索结果为：{graph_answer} "if graph_answer != "" else "")
    print(system_str, query)

    answer_json = gpt4_api(system_str, [construct_user(query)], temperature=0, top_p=0.1, response_format={ "type": "json_object" })
    start_time = log_step_time(start_time, "get final answer")
    print(answer_json)
    answer = "答案生成失败"
    src = None
    if answer_json != None:
        answer_json = json.loads(answer_json)
        if 'ans' in answer_json.keys() and 'src' in answer_json.keys():
            answer = answer_json['ans']
            src_ids = answer_json['src']
            if src_ids != None and isinstance(src_ids, list):
                src = [srcs[src_id] for src_id in src_ids if src_id < len(srcs)]

    yield {'progress': 100, 'message': {'ans': answer, 'src': src}}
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

def get_contexts(query, strategy, top_k, database_name, filling_table=False):
    
    # filter = {}
    try:
        if strategy is not None:
            triples = strategy["triples"]
        else:
            triples = []
    except:
        return "", "", []
    
    contexts = []
    context_contents = []
    contexts_with_metadatas = []
    if not filling_table:
        contexts, context_contents, content_with_score, contexts_with_metadatas = query_db(query, top_k, database_name)
        # print("[results]: ", results)
        to_log_file("fill", f"=== query: {query} ===")
        to_log_file("fill", "content_with_score (origin query):\n" + "\n".join(content_with_score))

    # top_k = #min(8, 20 // len(triples)) # 控制总结果数不要太多
    if top_k < 1:
        top_k = 1
    for triple in triples:
        try:
            triple_str = f"['{triple['s']}', '{triple['p']}', '{triple['o']}']"
        except:
            triple_str = str(triple)
        new_contexts, new_context_contents, content_with_score, new_contexts_with_metadatas = query_db(query, top_k, database_name)
        to_log_file("fill", f"=== triple_str: {triple_str} ===")
        to_log_file("fill", "content_with_score (triple query):\n" + "\n".join(content_with_score))
        
        contexts += new_contexts
        context_contents += new_context_contents
        contexts_with_metadatas += new_contexts_with_metadatas
    # 用set去重
    print("Number of contexts before deduplication: ", len(contexts))
    contexts = list(set(contexts))
    print("Number of contexts after deduplication: ", len(contexts))

    context_contents = list(set(context_contents))

    seen = set()
    contexts_with_metadatas = [d for d in contexts_with_metadatas if d['data'] not in seen and not seen.add(d['data'])]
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
    return contexts, context_contents, contexts_with_metadatas



def get_strategy(query, schema, reasoning=False, filling_table=False, extra_knowledge=""):
    template = template1_table if filling_table else template1_qa
    sys_prompt = template.format(schema, "简短分析一下，并" if reasoning else "不输出额外内容，直接", f"可能需要的额外知识：{extra_knowledge}" if extra_knowledge != "" else "")
    response_format = None if reasoning else { "type": "json_object" }
    raw_answer = gpt4_api(sys_prompt, [construct_user("你好"), construct_assistant("你好，需要查询什么信息？"), construct_user(query)], response_format=response_format) # 强制用json回答
    # print("raw_answer: ", raw_answer)
    # intention = raw_answer.split("::")[0][-1] # 取最后一个字符
    # strategy = raw_answer.split("::")[1]

    # pattern = r'{\s*"intention":.*}'
    pattern = r'{.*}'
        
    match = extract_json_key(raw_answer, pattern)
    if match:
        return match
        
    return {"intention": "b", "triples": []}

def get_strategy_bulk(queries, schema, parallel=False, reasoning=False, filling_table=False, extra_knowledge=""):
    template = template_fill_table if filling_table else template1_qa
    response_format = None if reasoning else { "type": "json_object" }

    data_list = []
    for query in queries:
        sys_prompt = template.format(f"可能需要的额外知识：{extra_knowledge}" if extra_knowledge != "" else "")
        data_list.append((sys_prompt, [construct_user("你好"), construct_assistant("你好，需要查询什么信息？"), construct_user(query)]))
    
    raw_answers = gpt4s_bulk(data_list, parallel=parallel, response_format=response_format) # 强制用json回答
    # print(raw_answers)
    strategies = []
    for raw_answer in raw_answers:
        pattern = r'{.*}'
        match = extract_json_key(raw_answer, pattern)
        if match:
            strategies.append(match)
        else:
            strategy = {"intention": "b", "triples": []}
            strategies.append(strategy)
    return strategies

# def log_step_time(start_time, step_name):
#     log_str = f"[Time Used]: [{step_name}] {time.time() - start_time}s"
#     to_log_file("fill", log_str)
#     print(log_str)
#     return time.time()

def extract_json_key(raw_str, pattern):
    match = re.search(pattern, raw_str, re.S)
    if match:
        json_str = match.group()
        try:
            print("json matched:\n", json_str)
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败：{e}")
            print("解析失败的返回结果：" + json_str)
    else:
        print("未找到匹配json")
        print("raw_str: "+raw_str)
    return None


if __name__ == "__main__":
    start_time = time.time()
    #  单号是1858-2的吸尘器定了多少箱，谁发的货？
    # print(get_answer2("查一下表格“发货联系单xlsx”的货物信息，我想知道编号是1858-2的吸尘器的数量"))
    # print(get_answer2("查一下在杨某审批的表格里，型号编号是WS642AE的吸尘器的重量"))
    for progress_upadate in get_answer2("什么人可以申请办理赴香港澳门逗留签注"):
        print(progress_upadate)
    # print(get_answer2("YKY公司2023年5月的资产总计是多少"))
    print("[Total Time Used]: ", time.time() - start_time, "s")
