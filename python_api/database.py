from typing import List, Dict

import hashlib
import openai
import pinecone

from utils import *

LOG_FILE = 'api.log'

def hash(content) -> str:
    hash_obj = hashlib.md5()
    hash_obj.update(content.encode("utf-8"))
    return hash_obj.hexdigest()

def init_db() -> pinecone.index.Index:
    openai.api_key = global_api_key
    pinecone.init(api_key=pinecone_api_key, environment="gcp-starter")
    index = pinecone.Index(pinecone_index_name)
    return index

def store_to_db(embeddings: Dict[str, List], mode: int, file_name: str = None, file_path: str = None) -> int:
    # 初始化 Pinecone
    index = init_db()

    #* Triple Mode
    if mode == 0:
        inputs = []
        count = 0
        embedding_length = len(embeddings)
        contents = [item[0] for item in embeddings]
        vectors = [item[1] for item in embeddings]

        # 构造 Pinecone index 数据格式
        for i in range(embedding_length):
            content = contents[i]
            embedding = vectors[i]
            inputs.append({
                "id": hash(content),
                "values": embedding,
                "metadata": {"data": content, "file_name": file_name, "file_path": file_path}
            })

        # 将 embedding 存入 Pinecone index
        try:
            response = index.upsert(inputs)
            count += int(response["upserted_count"])
            print(f"文件名: {file_name}, 文件路径: {file_path}, 插入数据库：{len(inputs)}条, 实际插入{int(response['upserted_count'])}条.")
        except Exception as e:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)
        return count

    #* Excel or Word Mode
    #* 其实与上面的 Triple Mode 代码一样, 为了后续可能的区分与修改, 这里复制了一遍
    if mode == 1:
        inputs = []
        count = 0
        embedding_length = len(embeddings)
        contents = [item[0] for item in embeddings]
        vectors = [item[1] for item in embeddings]

        # 构造 Pinecone index 数据格式
        for i in range(embedding_length):
            content = contents[i]
            embedding = vectors[i]
            inputs.append({
                "id": hash(content),
                "values": embedding,
                "metadata": {"data": content, "file_name": file_name, "file_path": file_path}
            })

        # 将 embedding 存入 Pinecone index
        try:
            response = index.upsert(inputs)
            count += int(response["upserted_count"])
            print(f"文件名: {file_name}, 文件路径: {file_path}, 插入数据库：{len(inputs)}条, 实际插入{int(response['upserted_count'])}条.")
        except Exception as e:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)
        return count

def load_from_db(content, embedding) -> str:
    """
    查询返回的数据格式如下:
    {
        'matches': [
            {
                'id': '82568d95b4bbe32662719c2dbdd8e698',
                'metadata': {
                    'data': 'ORIGINAL_DATA',
                    'file_name': 'FILE_NAME',
                    'file_path': 'FILE_PATH'
                },
                'score': 0.999999881,
                'values': []
            }
        ],
        'namespace': ''
    }
    """
    # 查询 Pinecone index
    index = init_db()
    results = index.query(
        top_k=5, 
        vector=embedding,
        include_metadata=True
    )
    contexts = [item['metadata']['data'] for item in results['matches']]

     # 构造 Prompt 并调用 GPT-4 API
    prompt = "\n\n" + "\n\n---\n\n".join(contexts) + "\n\n-----\n\n"
    print(prompt)
    answer = gpt4_api(content, [construct_user(prompt)])
    return answer


def clear_db() -> str:
    index = init_db()
    delete_response = index.delete(deleteAll=True, nameSpace="filecopilot")
    return delete_response
