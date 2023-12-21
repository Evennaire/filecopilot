from typing import List, Dict, Tuple

import json
import openai
from utils import *

LOG_FILE = 'api.log'

def process_embedding(text, mode: int, model: str ="text-embedding-ada-002") -> Dict[str, List]:
    openai.api_key = global_api_key

    #* Excel or Word Mode
    #* Output:
    #*     embeddings = [(content1, vector1, metadata1), (content2, vector2, metadata2), ... (contentN, vectorN, metadataN)]
    if mode == 1:
        embeddings = []
        contents = []
        vectors = []
        metadatas = []

        nodes = []
        properties = []
        relations = []
        nodes_to_properties = {} # dict of {"张三": {"学号": "20210101"}}

        file_name = text[0]["file"]["name"]
        file_path = text[0]["file"]["path"]
        basic_metadata = {
            "file_name": file_name,
            "file_path": file_path
        }

        for sheet in text:
            if sheet["para"] is not None:
                content = str(sheet["para"])
                contents.append(content)
            if sheet["nodes"] is not None:
                nodes = nodes + sheet["nodes"]
            if sheet["properties"] is not None:
                properties = properties + sheet["properties"]
            if sheet["relations"] is not None:
                relations = relations + sheet["relations"]

        nodes = [node for node in nodes if (node[0] and type(node[0]) != dict)]
        properties = [n_property for n_property in properties if n_property[0] and n_property[1] and n_property[2] and type(n_property[0]) != dict]
        relations = [relation for relation in relations if relation[0] and relation[2] and type(relation[0]) != dict and type(relation[2]) != dict]
        for node in nodes:
            nodes_to_properties[node[0]] = {}
        for n_property in properties:
            nodes_to_properties[n_property[0]][n_property[1]] = n_property[2]

        triples = nodes + properties + relations
        for content in contents:
            metadatas.append(basic_metadata)
        for triple in triples:
            triple_metadata = nodes_to_properties[triple[0]] if triple[0] in nodes_to_properties else {}
            triple_metadata = {**triple_metadata, **basic_metadata}
            metadatas.append(triple_metadata)
        contents = contents + [str(triple) for triple in triples]

        # print(len(contents))
        # print(len(metadatas))
        # with open ("metadatas.json", "w") as f:
        #     json.dump(metadatas, f, ensure_ascii=False, indent=4)

        try:
            response = openai.Embedding.create(
                model=model,
                input=contents
            )
            if response and 'data' in response and len(response['data']):
                vectors = [item['embedding'] for item in response['data']]
                assert len(vectors) == len(contents)
                embeddings = list(zip(contents, vectors, metadatas))
            else:
                raise ValueError("No data returned")
        except Exception as e:
            print(print(f"Error: {e}"))
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)

        # with open("embeddings.json", "w") as f:
        #     json.dump(embeddings, f, ensure_ascii=False, indent=4)
        return embeddings

    #* Query Mode
    #* Output:
    #*     vectors = [vector1, vector2, ... vectorN]
    if mode == 2:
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
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)
