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

def store_to_db(embeddings: Dict[str, List]) -> int:
    # 初始化 Pinecone
    index = init_db()

    inputs = []
    count = 0
    embedding_length = len(embeddings)
    contents = [item[0] for item in embeddings]
    vectors = [item[1] for item in embeddings]
    metadatas = [item[2] for item in embeddings]

    file_name = metadatas[0]["file_name"]
    file_path = metadatas[0]["file_path"]

    # 构造 Pinecone index 数据格式
    for i in range(embedding_length):
        content = contents[i]
        embedding = vectors[i]
        inputs.append({
            "id": hash(content),
            "values": embedding,
            "metadata": {"data": content, **metadatas[i]}
        })
    
    BATCH_SIZE = 200  # 根据需要调整批处理的大小

    # 将 embedding 存入 Pinecone index
    try:
        for batch_start in range(0, len(inputs), BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, len(inputs))
            batch_inputs = inputs[batch_start:batch_end]
            response = index.upsert(batch_inputs)
            count += int(response["upserted_count"])
            print(f"批次 {batch_start} - {batch_end}, 插入数据库：{len(batch_inputs)}条, 实际插入{int(response['upserted_count'])}条.")
    except Exception as e:
        print(f"Error: {e}")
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
