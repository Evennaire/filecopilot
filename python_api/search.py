# 流程：先识别实体，再搜索

from database import init_db
from embedding import process_embedding
from utils import *


# 判断用户意图（纯聊天？）
# 输入：图谱的结构
# 输出：智能判断使用哪种查询方式

# 判断：纯聊天还是查询

index = init_db()
query = "找到"

def load(content, embedding) -> str:
    """
    查询返回的数据格式如下:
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
    
    # 查询 Pinecone index
    
    # results = index.query(
    #     top_k=5, 
    #     vector=embedding,
    #     include_metadata=True
    # )
    # contexts = [item['metadata']['data'] for item in results['matches']]
    
    # # 构造 Prompt 并调用 GPT-4 API
    # prompt = "\n\n" + "\n\n---\n\n".join(contexts) + "\n\n-----\n\n"
    # print(prompt)
    # answer = gpt4_api(content, [construct_user(prompt)])
    answer = gpt4_api(content, [])
    return answer



def gen_prompt(query, schema):
    prompt = f""


def get_answer(query):

    embedding = process_embedding(query, 0)
    answer = load(query, embedding)
    return answer