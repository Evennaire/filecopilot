# -*- coding: utf-8 -*-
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

template1_keys = """你是一个非常优秀的数据分析师。我们从表格中提取了一个组织的重要数据，为每个存在有效数据的单元格添加一系列标签（可能来自文件名、行标题、列标题、表格备注信息等），并把每个单元格数据的【标签列表】作为一条记录存入向量数据库中，以便语义检索。
现在有一个聊天机器人，它会在数据库中检索相关信息后，回答用户的问题。这是现在的数据库中所有的标签：

{}

请你理解用户最新的一条查询的意图。我会给你用户和聊天机器人的一些历史对话记录，如有需要，可以结合历史记录补全最新查询中的指代和模糊的部分。
请你认真查看上面给出的标签库，然后{}回答查询哪些标签序列可能对回答用户问题有帮助，未知的元素用"..."代替。
如果你发现为了完成用户查询，需要检索出所有相关的数据条目（穷尽查询），例如需要知道所有人、所有项目才能回答，那么你需要参考数据库中的标签，给出严格的查询条件，即数据的标签或value必须含有哪些已有标签，在bool字段中表示。列表第一个维度表示or，第二个维度表示and，如下面的例子中给出的就是：查询同时包含"label1"和"label2"，或包含"label3"的数据。给出的标签必须在数据库的标签里有对应。如果不是该类型的查询，bool字段为空列表。

用json给出你的答案，格式类似这样：

{{
    "understanding": ...,
    "queries": [
        [ "label1-1", "label1-2", "label1-3", ... ],
        [ "label2-1", "label2-2", ... ],
        ...
    ],
    "bool": [
        [ "label1", "label2", ...],
        [ "label3" ]
    ]
}}
{}
请注意，用户的查询意图只包括当前最新的查询，不包括历史查询。
"""
#例如“统计机构A的总员工数”、“查找X的所有论文”、“给出2001年到2024年资产变化趋势，计算方差和均值”等问题，


template1_complete = """你是一个非常优秀的数据挖掘专家。我们从表格中提取了一个组织的重要数据，为每个存在有效数据的单元格添加一系列标签（可能来自文件名、行标题、列标题、表格备注信息等），并把每个单元格数据的【标签列表】作为一条记录存入向量数据库中，以便语义检索。
现有一个写作助手机器人，用户会向他提供正在写作的文本（包含一些空缺），机器人会在数据库中检索相关信息后，补全用户留下的空缺。
待补全的内容会使用以下2种方式之一标出：
1. 使用双问号“??”标记，如“公司的总资产为??万元”；
2. 使用双方括号“[[]]”标记，括号范围内为对待补全内容的描述，如“公司的经营状况为[[关于本年度经营状况的描述]]”。

这是现在的数据库中所有的标签：

{}

请你仔细分析用户发来的文本中的标记。
请你认真查看上面给出的标签库，然后{}回答查询哪些标签序列可能对回答用户问题有帮助，未知的元素用"..."代替。
如果你发现为了得到所需的信息，需要检索出所有相关的数据条目，例如“统计机构A的总员工数”、“查找X的所有论文”、“给出2001年到2024年资产变化趋势，计算方差和均值”等问题，你需要参考数据库中的标签，给出严格的查询条件，即数据的标签或value必须含有哪些已有标签，在bool字段中表示。列表第一个维度表示or，第二个维度表示and，如下面的例子中给出的就是：查询同时包含"label1"和"label2"，或包含"label3"的数据。如果不是该类型的查询，bool字段为空列表。

用json给出你的答案，格式类似这样：

{{
    "understanding": ...,
    "queries": [
        [ "label1-1", "label1-2", "label1-3", ... ],
        [ "label2-1", "label2-2", ... ],
        ...
    ],
    "bool": [
        [ "label1", "label2", ...],
        [ "label3" ]
    ]
}}
{}
请注意，用户的查询意图只包括当前最新的查询，不包括历史查询。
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


# 去掉了CQL和图数据库结果的输出{}{}
template3 = """请你扮演一个知识管理系统中的聊天机器人，根据这些从知识库中检索出来的信息条目，清晰地回答用户的任何问题。你主要需要关注用户最新的问题，历史对话记录只是为了帮助你理解用户的意图，不用参考它们的答案或格式。

向量数据库检索到的条目为：
{}
请你用json格式返回详细的推理分析过程、答案和对应的来源条目的序号（可能有多个），格式为：{{"reason": <string>, "ans": <string>, "src": [<int>, <int>, ...]}}
推理分析过程在"reason"字段里，第一句话先简单总结得到答案的方法，然后给出具体推理分析过程，如涉及计算则列出公式和详细的代入计算过程，如设计分析趋势则列出每一项的值进行对比。
答案在"ans"字段里，需要对用户的问题作出完整的回应，如果问题中要求分析，必须也给出简单的分析。
"""

template_fill_table = """
为了便于语义检索，知识以三元组的形式被存储在一个向量数据库中。根据用户输入的检索问题，请参考额外知识，输出查询哪些三元组可能对回答问题有帮助，用json给出答案。其中，三元组只需要填充需要查询的关键词即可，其它可以留空。如需要查询关键词A、B和C，你只需要输出：{{"triples": [ {{ "s": A,"p": "", "o":"" }}, {{ "s": B,"p": "", "o":"" }}, {{ "s": C,"p": "", "o":"" }}]}}
可以参考的额外知识：
{}
三元组数量控制在5个以内，尽量简短。直接输出json，不要输出额外内容。
"""

template3_complete = """请你扮演一个能够访问用户知识库的写作助手，根据这些从知识库中检索出来的信息条目，补全用户的写作内容。用户会将待补全的内容使用以下2种方式之一标出：
1. 使用双问号“??”标记，如“公司的总资产为??万元”；
2. 使用双方括号“[[]]”标记，括号范围内为对待补全内容的描述，如“公司的经营状况为[[关于本年度经营状况的描述]]”。

请你用json格式的列表，按顺序返回每一个补全的内容和对应的来源条目的序号（可能有多个），格式为：
{{
    "results": [
        {{"completion": <string>, "src": [<int>, <int>, ...]}},
        {{"completion": <string>, "src": [<int>, <int>, ...]}},
        ...
    ]
}}

=======================================
向量数据库检索到的条目为：
{}
"""


def get_answer2(query, database_name, question_id, display_settings=None, history_window_size=5, completeMode=False):
    '''
    对外 API（问答）
    '''
    query_record = {"content": query, "role": "user", "questionId": question_id} # 需要question_id
    # DBManager.add_chat_record(database_name, construct_user(query))
    if not completeMode:
        DBManager.add_chat_record(database_name, query_record)
    # 筛去 role 为 'process'等的
    history = DBManager.get_chat_history_by_roles(database_name, ['user', 'assistant'])[-history_window_size:]
    # history = DBManager.get_chat_history(database_name)[-history_window_size:]
    start_time = time.time()
    # with open("search_dev/transformed_data.json", "r", encoding="utf-8") as f:
    #     data = json.load(f)
    # schema = get_schema_from_json(data)

    # STEP 0: 读取schema
    # schema = get_ontology()
    # start_time = log_step_time(start_time, "get_onotology")
    key_list = DBManager.get_standard_keys_list(database_name)
    start_time = log_step_time(start_time, "get_standard_keys_list")
    
    # STEP 1.1: 识别带查询三元组
    # strategy = get_strategy(query, schema)
    # start_time = log_step_time(start_time, "get_strategy")

    # if "intention" in strategy and strategy["intention"] == "a":
    #     yield {'progress': 100, 'message': strategy["response"]} # 纯聊天
    #     return
    
    # yield {'progress': 20, 'message': 'STEP 1.1 识别待查询三元组 done', 'result': str(strategy)}

    reasoning = display_settings.get("problemUnderstanding", "disabled") == "enabled" if display_settings else True
    strategy = generarate_query_texts(history, key_list, reasoning, completeMode)
    start_time = log_step_time(start_time, "generate_query_keys")

    if strategy == None:
        yield {
            'progress': 100, 
            'message': {
                'ans': "LLM调用失败", 
                'context': [], 
                'src': []
            }
        }
        return

    if "bool" in strategy and strategy["bool"]:
        result_summary = f"查询所有包含一组关键词的条目，共{len(strategy['bool'])}组"
        result = [' '.join(keywords) for keywords in strategy['bool']]
    else:
        result_summary = f"查询和一组关键词语义相近的条目，共{len(strategy['queries'])}组"
        result = [' '.join(keywords) for keywords in strategy["queries"]] if "queries" in strategy else ""
    understanding = strategy["understanding"] if "understanding" in strategy else ""
    # yield {'progress': 30, 'message': 'STEP 1 分析待查关键词 done', 'result': str(strategy)}
    yield {
        'progress': 30,
        'message': [
            'STEP 1 生成查询关键词 完成',
            'STEP 1 Generating searching keywords DONE'
        ],
        'result_summary': result_summary,
        'result': result, # list
        'understanding': understanding
    }

    # STEP 1.2: 查询向量数据库
    if 'bool' in strategy and strategy['bool'] is not None and len(strategy['bool']) > 0:
        # 精确查询
        dataitems = []
        srcs = []
        DBManager.load(database_name)
        all_data = DBManager.get_data(database_name)
        all_keys = DBManager.get_standard_keys_list(database_name) # 没有对文档提取key
        for dataitem in all_data:
            para = dataitem['content']['para']
            search_text = ", ".join(para['keys'].values()) + str(para['value']) if isinstance(para, dict) else para
            # searching_keys = strategy['bool'] if isinstance(para) else para # TODO 这里要做什么，isinstance需要两个参数
            searching_keys = strategy['bool']
            # 强制删除在keylist里没有的
            searching_keys = [[key for key in key_list if key in str(all_keys)] for key_list in searching_keys]
            searching_keys = [key_list for key_list in searching_keys if len(key_list) > 0]
            if any(all(key in search_text for key in key_list) for key_list in searching_keys):
                dataitems.append(para)
                srcs.append(dataitem['content']['src'])
    else:
        # 语义匹配查询
        contexts, context_contents, contexts_with_metadatas = get_contexts(query, strategy, 10, database_name)
        print(context_contents)
        
        start_time = log_step_time(start_time, "get_contexts")

        ids = []
        for context_with_metadata in contexts_with_metadatas:
            content = context_with_metadata['data']
            metadata = context_with_metadata['metadata']
            ids.append(metadata['id'])
        
        dataitems = []
        srcs = []
        DBManager.load(database_name)
        for id in ids:
            dataitem = DBManager.get_data_by_id(id, database_name, reload=False) # 避免重复加载
            dataitems.append(dataitem['content']['para'])
            srcs.append(dataitem['content']['src'])
    
    dataitems_summary = f"共搜索到{len(dataitems)}条数据"
    context_contents_full = "\n".join([f"[{i}] {str(para)} (source: {src['src_file_name']})" for i, para, src in zip(range(len(dataitems)), dataitems, srcs)])

    print(context_contents_full)

    start_time = log_step_time(start_time, "get context data details")

    # yield {'progress': 60, 'message': 'STEP 2 查询向量数据库 done', 'result': str(context_contents)}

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

    for dataitem in dataitems:
        print(dataitem)
    

    yield {
        'progress': 70, 
        'message': [
            'STEP 2 查询数据库 完成',
            'STEP 2 Retrieving from database DONE'
        ], 
        'result_summary': dataitems_summary,
        'result': [', '.join(dataitem['keys'].values()) + ": " + str(dataitem['value']) if isinstance(dataitem, dict) else dataitem for dataitem in dataitems]
    }
    

    # # TODO 要不要给GPT source
    # system_str = template3.format(context_contents_full, f"图数据库的检索语句为：{CQL}" if graph_answer != "" else "", f"图数据库的检索结果为：{graph_answer} "if graph_answer != "" else "")
    # print(system_str, query)

    # # history.append(construct_user(query)) # 在函数开头已经添加了
    # answer_json = gpt4_api(system_str, history, temperature=0, top_p=0.1, response_format={ "type": "json_object" })
    # start_time = log_step_time(start_time, "get final answer")
    # print(answer_json)
    # answer = "答案生成失败"
    # src = []
    # if answer_json != None:
    #     answer_json = json.loads(answer_json)
    #     if 'ans' in answer_json.keys() and 'src' in answer_json.keys():
    #         answer = answer_json['ans']
    #         src_ids = answer_json['src']
    #         if src_ids != None and isinstance(src_ids, list):
    #             src = [srcs[src_id] for src_id in src_ids if src_id < len(srcs)]

    # # DBManager.add_chat_record(database_name, construct_assistant(answer))
    # yield {'progress': 100, 'message': {'ans': answer, 'src': src}}
    # # return "图数据库检索结果：" + str(graph_answer)
    template = template3_complete if completeMode else template3
    system_str = template.format(context_contents_full)
    print(system_str, query)

    # history.append(construct_user(query)) # 在函数开头已经添加了
    answer_json = gpt4_api(system_str, [construct_user(understanding)], temperature=0, top_p=0.1, response_format={ "type": "json_object" })
    start_time = log_step_time(start_time, "get final answer")
    print(answer_json)

    if completeMode: # 写作补全模式
        results = None
        if answer_json != None:
            answer_json = json.loads(answer_json)
            if 'results' in answer_json.keys():
                results = answer_json['results']
                for result in results:
                    # completion = result['completion']
                    src_ids = result['src']
                    if src_ids != None and isinstance(src_ids, list):
                        result['src'] = [{**srcs[src_id], 'src_text': dataitems[src_id]} for src_id in src_ids if src_id < len(srcs)]

        yield {'progress': 100, 'message': results}
    else:
        answer = "答案生成失败"
        src = []
        if answer_json != None:
            answer_json = json.loads(answer_json)
            if 'ans' in answer_json.keys() and 'src' in answer_json.keys() and 'reason' in answer_json.keys():
                answer = answer_json['ans']
                src_ids = answer_json['src'] # 在给出的context的第几个
                reason = answer_json['reason']
                # data_ids = [ids[src_id] for src_id in src_ids if src_id < len(ids)] # 在数据库里的id
                contexts_items = [dataitems[src_id] for src_id in src_ids if src_id < len(dataitems)]
                contexts = [', '.join(dataitem['keys'].values()) + ": " + str(dataitem['value']) if isinstance(dataitem, dict) else dataitem for dataitem in contexts_items]
                if src_ids != None and isinstance(src_ids, list):
                    src = [srcs[src_id] for src_id in src_ids if src_id < len(srcs)]

        # DBManager.add_chat_record(database_name, construct_assistant(answer))
        yield {
            'progress': 99, 
            'message': [
                'STEP 3 AI智能分析 完成',
                'STEP 3 AI reasoning DONE'
            ], 
            'result_summary': reason[:10],
            'result': [reason]
        }
        yield {
            'progress': 100, 
            'message': {
                'ans': answer, 
                'context': contexts, 
                'src': src
            }
        }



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
    
    queries = strategy.get("queries", []) if isinstance(strategy, dict) else []
    
    contexts = []
    context_contents = []
    contexts_with_metadatas = []
    if not filling_table:
        contexts, context_contents, content_with_score, contexts_with_metadatas = query_db(query, top_k, database_name)
        # print("[results]: ", results)
        to_log_file(f"=== query: {query} ===")
        to_log_file("content_with_score (origin query):\n" + "\n".join(content_with_score))

    top_k = max(min(8, 20 // len(queries)), 3) if queries else 0 # 控制总结果数合理
    for sub_query in queries:
        # try:
        #     triple_str = f"['{triple['s']}', '{triple['p']}', '{triple['o']}']"
        # except:
        #     triple_str = str(triple)
        sub_query = str(sub_query)
        new_contexts, new_context_contents, content_with_score, new_contexts_with_metadatas = query_db(sub_query, top_k, database_name)
        to_log_file(f"=== sub_query: {sub_query} ===")
        to_log_file("content_with_score (sub_query):\n" + "\n".join(content_with_score))
        
        contexts += new_contexts
        context_contents += new_context_contents
        contexts_with_metadatas += new_contexts_with_metadatas
    # 用set去重
    to_log_file(f"Number of contexts before deduplication: {len(contexts)}")
    contexts = list(set(contexts))
    to_log_file(f"Number of contexts after deduplication: {len(contexts)}")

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

def generarate_query_texts(history, key_list, reasoning=False, extra_knowledge="", completeMode=False):
    template = template1_complete if completeMode else template1_keys
    sys_prompt = template.format(
        key_list,
        # "简短分析一下，并" if reasoning else "不输出额外内容，直接",
        '在"understanding"字段中说明你对问题的理解（如果你给出了多条标签序列，说明你这样拆分的原因），并' if reasoning else '不需要输出对问题的理解，将"understanding"字段留空，直接',
        f"可能需要的额外知识：{extra_knowledge}" if extra_knowledge != "" else ""
    )
    # response_format = None if reasoning else { "type": "json_object" }
    response_format = { "type": "json_object" }
    # history = [construct_user("你好"), construct_assistant("你好，需要查询什么信息？"), construct_user(query)]
    raw_answer = gpt4_api(sys_prompt, history, model="gpt-4o", response_format=response_format) # 强制用json回答
    # print("raw_answer: ", raw_answer)
    if raw_answer == None:
        return None
    pattern = r'{.*}'
        
    match = extract_json_key(raw_answer, pattern)
    if match:
        if not reasoning and "queries" in match:
            return {"queries": match["queries"]}
        return match
        
    return {"queries": []}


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
    database_name = "salary"
    #  单号是1858-2的吸尘器定了多少箱，谁发的货？
    # print(get_answer2("查一下表格“发货联系单xlsx”的货物信息，我想知道编号是1858-2的吸尘器的数量"))
    # print(get_answer2("查一下在杨某审批的表格里，型号编号是WS642AE的吸尘器的重量"))
    # for progress_update in get_answer2("什么人可以申请办理赴香港澳门逗留签注", database_name):
    # for progress_update in get_answer2("杨丽丽工资能收到多少钱", database_name):
    for progress_update in get_answer2("谁分享了AI可视化项目", 'meeting', 'tmp_id', history_window_size=1):
        print("sent: " + str(progress_update))
    # print(get_answer2("YKY公司2023年5月的资产总计是多少"))
    print("[Total Time Used]: ", time.time() - start_time, "s")
