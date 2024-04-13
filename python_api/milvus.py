from typing import List, Dict
from embedding import process_embedding

import hashlib
import openai
# Imports a PyMilvus package:
from pymilvus import (
    connections,
    utility,
    FieldSchema,
    CollectionSchema,
    DataType,
    Collection,
)

from utils import *

LOG_FILE = 'api.log'

def hash(content) -> str:
    hash_obj = hashlib.md5()
    hash_obj.update(content.encode("utf-8"))
    return hash_obj.hexdigest()

def init_db():
    openai.api_key = global_api_key
    connections.connect("default", host=milvus_host, port=milvus_port)

    if milvus_collection_name in utility.list_collections():
        collection = Collection(name=milvus_collection_name)
    else:
        # Creates a collection:
        fields = [
            FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=10000, is_primary=True, auto_id=False),
            FieldSchema(name="data", dtype=DataType.VARCHAR, max_length=10000),
            FieldSchema(name="embeddings", dtype=DataType.FLOAT_VECTOR, dim=1536),
            FieldSchema(name="metadata", dtype=DataType.JSON)
        ]
        schema = CollectionSchema(fields, "a description")
        collection = Collection(milvus_collection_name, schema)

    # print(collection)
    return collection

def store_to_db_milvus(embeddings: Dict[str, List]) -> int:
    # 初始化 Pinecone
    collection = init_db()

    inputs = [[],[],[],[]] # 
    count = 0
    embedding_length = len(embeddings)
    contents = [item[0] for item in embeddings]
    vectors = [item[1] for item in embeddings]
    metadatas = [item[2] for item in embeddings]

    # # 构造 Pinecone index 数据格式
    # for i in range(embedding_length):
    #     content = contents[i]
    #     embedding = vectors[i]
    #     inputs.append({
    #         "id": hash(content),
    #         "values": embedding,
    #         "metadata": {"data": content, **metadatas[i]}
    #     })

    for i in range(embedding_length):
        content = contents[i]
        embedding = vectors[i]
        metadata = metadatas[i]
        inputs[0].append(hash(content))
        inputs[1].append(str(content))
        inputs[2].append(embedding)
        inputs[3].append(metadata)

    BATCH_SIZE = 200  # 根据需要调整批处理的大小

    # 将 embedding 存入 Pinecone index
    try:
        for batch_start in range(0, len(inputs[0]), BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, len(inputs[0]))
            batch_inputs = [inputsx[batch_start:batch_end] for inputsx in inputs]
            response = collection.insert(batch_inputs)
            count += int(response.insert_count)
            print(f"批次 {batch_start} - {batch_end}, 插入数据库：{len(batch_inputs[0])}条, 实际插入{int(response.insert_count)}条.")
    except Exception as e:
        print(f"Error: {e}")
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)
            
    index = {
        "index_type": "IVF_FLAT",
        "metric_type": "L2",
        "params": {"nlist": 128},
    }
    collection.create_index("embeddings", index)

    return count

def search_db(embedding, top_k) -> list:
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
    collection = init_db()
    collection.load()

    # results = index.query(
    #     top_k=5, 
    #     vector=embedding,
    #     include_metadata=True
    # )

    search_params = {
        "metric_type": "L2",
        "params": {"nprobe": 10},
    }
    result = collection.search(embedding, "embeddings", search_params, limit=top_k, output_fields=["data", "metadata"])
    
    assert len(result) == 1
    hits = result[0]
    # assert len(hits) == top_k
    print(f"- Total hits: {len(hits)}, hits ids: {hits.ids} ")
    # print(hits[0].entity)
    # print(f"- Top1 hit id: {hits[0].id}, distance: {hits[0].distance}, score: {hits[0].score} ")
    
    return hits

def clear_db() -> str:
    connections.connect("default", host=milvus_host, port=milvus_port)
    if milvus_collection_name in utility.list_collections():
        res = utility.drop_collection(milvus_collection_name)
    else:
        res = "collection not exists"
    print("已删除（清空）集合：" + milvus_collection_name)
    return res

if __name__ == "__main__":
    # 打印所有集合
    connections.connect("default", host=milvus_host, port=milvus_port)
    collections = utility.list_collections()
    print(collections)
 
    # 检查数据库数据条目数量
    collection = init_db()
    count = collection.num_entities
    print(count)

    embedding = process_embedding("['公司', '资产', '资产总计']", 2)
    results = search_db(embedding, 10)
    print(results)

    # 删除当前集合
    # clear_db()

    