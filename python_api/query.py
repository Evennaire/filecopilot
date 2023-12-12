from utils import *
from embedding import *
from database import *
from graph_database import *

def answer_query(query):
    intention, text = query_classify(query)
    if intention == "a":
        return graph_query(text)
    elif intention == "b":
        return vector_query(text)
    elif intention == "c":
        return text

def query_classify(query):
    # ontology_str = """
    #     - Entities:
    #         1 学生: attributes include name, 电话,住址,父母
    #         2.老师: attributes include name,负责班级,电话,工资
    #         3.班级: attributes include name,学生人数
    #     - Relationships:
    #         1.有学生: connects 班级 to 学生
    #         2.有老师: connects 班级 to 老师.
    # """
    ontology_str = get_ontology()
    system_info = f"""
        以下是当前知识图谱数据库的ontology:
        {ontology_str}
        根据以上知识图谱数据库的信息，你需要先对用户的查询语句作意图分类:
            a.可以在知识图谱数据库中精确查询。这要求你对要查询的实体和类型有很高的置信度，认为它们可以被精确匹配。否则，使用向量数据库匹配
            b.需要在向量数据库中语义匹配出相似的文本后经过处理给出回答
            c.不需要查询，只是简单聊天
        请输出意图类别 (a/b/c) 如果是a，额外给出知识图谱的cypher查询语句;如果是b，额外给出需要匹配的文本;如果是c，额外给出回答
        类别和额外内容以三个英文冒号分隔
    """
    print(system_info)
    classify = gpt4_api(system_info, [construct_user("你好"), construct_assistant("c:::你好，需要查询什么信息？"), construct_user(query)])
    intention = classify.split(":::")[0]
    text = classify.split(":::")[1]
    return intention, text


def graph_query(text):
    res = exec_query(text)
    if len(res) == 0:
        return "对不起，没有查询到相关信息"
    return res

def vector_query(text):
    embedding = process_embedding(text, 2)
    answer = load_from_db(text, embedding)
    return answer