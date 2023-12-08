import sys
sys.path.append("..")
from typing import List, Dict
from database import init_db
import json
import openai
import pinecone
from utils import *
import time

index = init_db()
LOG_FILE = 'api.log'
def store_to_db2(file_name: str, entries) -> int:
    # 构造 Pinecone index 数据格式
    
    inputs = []
    count = 0
    for entry in entries:
        content = entry["content"]
        embedding = entry["embedding"]
        metadata = entry["metadata"]
        metadata["file_name"] = file_name
        metadata["content"] = content

        inputs.append({
            "id": str(hash(str(metadata))),
            "values": embedding,
            "metadata": metadata
        })

    # 将 embedding 存入 Pinecone index
    try:
        response = index.upsert(inputs)
        count += int(response["upserted_count"])
        print(f"文件名：{file_name}, 插入数据库：{len(inputs)}条，实际插入{int(response['upserted_count'])}条")
    except Exception as e:
        with open(LOG_FILE, 'a') as f:
            print(f"Error: {e}", file=f)
    return count

def get_embedding(text, model: str ="text-embedding-ada-002"):
    try:
        response = openai.Embedding.create(
            model=model,
            input=text
        )
        if response and 'data' in response and len(response['data']):
            vectors = [item['embedding'] for item in response['data']]
            return vectors
        else:
            raise ValueError("No data returned")
    except Exception as e:
        with open(LOG_FILE, 'a') as f:
            print(f"Error: {e}", file=f)




def process_entries_for_pinecone(data):
    entries = []
    for line in data:
        for node in line["nodes"]:
            entry = {}
            entry["content"] = str(node)
            metadata = {}
            for p in line["properties"]:
                if p[0] == node[0] and p[2] != None:
                    metadata[p[1]] = p[2]
            entry["metadata"] = metadata
            entries.append(entry)
        for property in line["properties"]:
            entry = {}
            entry["content"] = str(property)
            metadata = {}
            for p in line["properties"]:
                if p[0] == property[0] and p[1] != property[1] and p[2] != None:
                    metadata[p[1]] = p[2]
            entry["metadata"] = metadata
            entries.append(entry)
        
        for relation in line["relations"]:
            entry = {}
            entry["content"] = str(relation)
            # entry["metadata"] = {"triple": relation}
            entry["metadata"] = {}
            entries.append(entry)
    
    # print(entries)

    embeddings = get_embedding([entry["content"] for entry in entries])
    for i in range(len(entries)):
        entries[i]["embedding"] = embeddings[i]
    return entries


def generate_pinecone_data(data):
    entries = process_entries_for_pinecone(data)

    with open("entries.json", "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=4)

    file_name = data[0]["file"]["name"]
    embedding_cnt = store_to_db2(file_name, entries)
    return embedding_cnt


if __name__ == "__main__":
    with open("transformed_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        generate_pinecone_data(data)
