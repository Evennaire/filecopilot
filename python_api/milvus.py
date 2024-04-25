from typing import List, Dict
from embedding import process_embedding

import hashlib
# Imports a PyMilvus package:
from pymilvus import (
    # connections,
    utility,
    FieldSchema,
    CollectionSchema,
    DataType,
    Collection,
    MilvusClient,
)

from utils import *

LOG_FILE = 'api.log'

def hash(content) -> str:
    hash_obj = hashlib.md5()
    hash_obj.update(content.encode("utf-8"))
    return hash_obj.hexdigest()

def init_db():
    if is_milvus_server:
        print("Milvus Database: connecting to ", milvus_host, milvus_port)
        milvus_client = MilvusClient(
            uri=f'http://{milvus_host}:{milvus_port}',
            db_name="default"
        )
    else:
        print("Milvus Database: connecting to ", milvus_endpoint, milvus_token)
        milvus_client = MilvusClient(
            uri=milvus_endpoint,
            token=milvus_token,
            db_name="default"
        )

    if milvus_collection_name in milvus_client.list_collections():
        print("Loading collection: ", milvus_collection_name)
    else:
        print("Creating collection: ", milvus_collection_name)
        schema = milvus_client.create_schema(
            auto_id=False,
            enable_dynamic_field=False,
        )
        schema.add_field(field_name="id", datatype=DataType.VARCHAR, max_length=10000, is_primary=True)
        schema.add_field(field_name="embeddings", datatype=DataType.FLOAT_VECTOR, dim=1536)
        schema.add_field(field_name="data", datatype=DataType.VARCHAR, max_length=10000)
        schema.add_field(field_name="metadata", datatype=DataType.JSON)

        index_params = milvus_client.prepare_index_params(
            field_name="embeddings",
            index_type="IVF_FLAT",
            metric_type="L2",
            params={"nlist": 128}
        )

        milvus_client.create_collection(
            collection_name=milvus_collection_name, 
            schema=schema, 
            index_params=index_params,
        )
        
        # print(milvus_client.describe_collection(collection_name=milvus_collection_name))

    return milvus_client

def get_index_from_milvus():
    if is_milvus_server:
        print("Milvus Database: connecting to ", milvus_host, milvus_port)
        milvus_client = MilvusClient(
            uri=f'http://{milvus_host}:{milvus_port}',
            db_name="default"
        )
    else:
        print("Milvus Database: connecting to ", milvus_endpoint, milvus_token)
        milvus_client = MilvusClient(
            uri=milvus_endpoint,
            token=milvus_token,
            db_name="default"
        )
    return milvus_collection_name, milvus_client.list_collections()

def set_milvus_index(index):
    global milvus_collection_name
    milvus_collection_name = index

def get_all_files_from_milvus():
    client = init_db()
    result = client.query(collection_name=milvus_collection_name, filter="id != ''", output_fields=["metadata"])
    file_names = set()
    for item in result:
        metadata = item["metadata"]  # Assuming metadata is stored as a JSON string
        src_file_name = metadata["src_file_name"]
        if src_file_name:
            file_names.add(src_file_name)
    return list(file_names)


def store_to_db_milvus(embeddings: Dict[str, List]) -> int:
    # 初始化 Pinecone
    client = init_db()

    inputs = []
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
        inputs.append({
            'id': hash(content),
            'embeddings': embedding,
            'data': str(content),
            'metadata': metadata
        })

    BATCH_SIZE = 200  # 根据需要调整批处理的大小

    # 将 embedding 存入 Pinecone index
    try:
        for batch_start in range(0, len(inputs), BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, len(inputs))
            batch_inputs = inputs[batch_start:batch_end]
            
            response = client.insert(milvus_collection_name, batch_inputs)
            insert_count = int(response['insert_count'])
            count += insert_count
            print(f"批次 {batch_start} - {batch_end}, 插入数据库：{len(batch_inputs)}条, 实际插入{insert_count}条.")
    except Exception as e:
        print(f"Error: {e}")
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)

    return count

def search_db(embedding, top_k) -> list:
    """
    查询返回的数据格式如下:
    [
        {
            'id': '614d81278c71307c4b9bb7c77cd008b8', 
            'distance': 0.46287423372268677, 
            'entity': {
                'metadata': {
                    'src_file_name': './files/河北省促进民间投资高质量发展若干措施的通知.docx', 
                    'src_file_path': '河北省促进民间投资高质量发展若干措施的通知.docx', 
                    'src_page': 0, 
                    'src_row': 0
                }, 
                'data': '河北省促进民间投资高质量发展的若干措施'
            }
        },
        ...
    ]
    """
    client = init_db()
    
    search_params = {
        "metric_type": "L2",
        "params": {"nprobe": 10},
    }
    result = client.search(
        collection_name = milvus_collection_name,
        data = embedding,
        limit=top_k,
        search_params=search_params,
        output_fields=["data", "metadata"]
    )
    
    assert len(result) == 1
    hits = result[0]
    # assert len(hits) == top_k
    print(f"- Total hits: {len(hits)}, hits ids: {[hit['id'] for hit in hits]} ")
    # print(hits[0].entity)
    # print(f"- Top1 hit id: {hits[0].id}, distance: {hits[0].distance}, score: {hits[0].score} ")
    
    return hits

def query_db(text, top_k):
    embedding = process_embedding(text, 2)
    results = search_db(embedding, top_k)

    contexts = [str(item['entity']['data']) for item in results]
    context_contents = [item['entity']['data'] for item in results]
    content_with_score = [f"({item['entity']['data']}, {item['distance']})" for item in results]
    contexts_with_metadatas = [item['entity'] for item in results]
    return contexts, context_contents, content_with_score, contexts_with_metadatas

def clear_db() -> str:
    if is_milvus_server:
        print("Milvus Database: connecting to ", milvus_host, milvus_port)
        milvus_client = MilvusClient(
            uri=f'http://{milvus_host}:{milvus_port}',
            db_name="default"
        )
    else:
        print("Milvus Database: connecting to ", milvus_endpoint, milvus_token)
        milvus_client = MilvusClient(
            uri=milvus_endpoint,
            token=milvus_token,
            db_name="default"
        )

    if milvus_collection_name in milvus_client.list_collections():
        res = milvus_client.drop_collection(milvus_collection_name)
    else:
        res = "collection not exists"
    print("已删除（清空）集合：" + milvus_collection_name)
    return res

if __name__ == "__main__":
    client = init_db()
    print(client.list_collections())
    print([client.query(collection_name=collection, output_fields=["count(*)"], filter='')[0]['count(*)'] for collection in client.list_collections()])

    # 测试加入数据pip
    json_contents = [
            {
            "src": {
                "src_file_name": "./files/河北省促进民间投资高质量发展若干措施的通知.docx",
                "src_file_path": "河北省促进民间投资高质量发展若干措施的通知.docx",
                "src_page": 0,
                "src_row": 0
            },
            "para": "河北省促进民间投资高质量发展的若干措施",
            "nodes": [],
            "properties": [],
            "relations": []
        }
    ]
    embeddings = process_embedding(json_contents,1)
    store_to_db_milvus(embeddings)

    # 测试查询数据
    contexts, context_contents, content_with_score, contexts_with_metadatas = query_db("['公司', '资产', '资产总计']", top_k=8)
    print(contexts_with_metadatas)

    # 测试输出源文件列表
    print(get_all_files_from_milvus())

    # ！测试删除当前集合！
    # clear_db()

    