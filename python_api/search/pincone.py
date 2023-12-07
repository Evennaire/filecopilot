from database import init_db, store_to_db
import json

# json_contents = json.loads(contents)
# # print(json_contents)
# embeddings = process_embedding(json_contents, 1)
# embedding_cnt = store_to_db(file_name, embeddings)

with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)


def generate_pinecone_data():
    pass