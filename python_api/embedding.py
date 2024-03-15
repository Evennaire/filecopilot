from typing import List, Dict, Tuple

import json
import openai
from utils import *

LOG_FILE = 'api.log'

def process_embedding(text, mode: int, model: str ="text-embedding-ada-002") -> Dict[str, List]:
    # openai.api_key = global_api_key

    client = AzureOpenAI(
        api_key=global_api_key_azure,
        api_version="2023-12-01-preview",
        azure_endpoint = global_endpoint_azure,
    )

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

        for dataitem in text:
            metadata = dataitem['src'] if 'src' in dataitem and dataitem['src'] != None else {}
            if dataitem["para"] is not None:
                content = str(dataitem["para"])
                contents.append(content)
                metadatas.append(metadata)
            if dataitem["nodes"] is not None:
                nodes += [triple + [metadata] for triple in dataitem["nodes"]]
            if dataitem["properties"] is not None:
                properties += [triple + [metadata] for triple in dataitem["properties"]]
            if dataitem["relations"] is not None:
                relations += [triple + [metadata] for triple in dataitem["relations"]]

        # 过滤三元组
        nodes = [node for node in nodes if (node[0] and type(node[0]) != dict)]
        properties = [n_property for n_property in properties if n_property[0] and n_property[1] and n_property[2] and type(n_property[0]) != dict]
        relations = [relation for relation in relations if relation[0] and relation[2] and type(relation[0]) != dict and type(relation[2]) != dict]
        # node其它property作为metadata
        for node in nodes:
            nodes_to_properties[node[0]] = {}
        for n_property in properties:
            nodes_to_properties[n_property[0]][n_property[1]] = n_property[2]

        # 三元组加入content和metadata
        triples = nodes + properties + relations
        for triple in triples:
            triple_metadata = nodes_to_properties[triple[0]] if triple[0] in nodes_to_properties else {}
            triple_metadata = {**triple_metadata, **triple[3]}
            metadatas.append(triple_metadata)
        contents = contents + [str(triple[0:3]) for triple in triples]

        # print(len(contents))
        # print(len(metadatas))
        # with open ("metadatas.json", "w") as f:
        #     json.dump(metadatas, f, ensure_ascii=False, indent=4)

        try:
            embeddings_all = []
            chunk_size = 500
            for i in range(0, len(contents)//chunk_size + 1):
                contents_chunk = contents[i*chunk_size : min(len(contents), (i+1)*chunk_size)]
                metadatas_chunk = metadatas[i*chunk_size : min(len(metadatas), (i+1)*chunk_size)]
                response = client.embeddings.create(
                    model=model,
                    input=contents_chunk
                )
                if response and len(response.data):
                    vectors = [item.embedding for item in response.data]
                    assert len(vectors) == len(contents_chunk)
                    embeddings = list(zip(contents_chunk, vectors, metadatas_chunk))
                else:
                    raise ValueError("No data returned")
                embeddings_all.extend(embeddings)
        except Exception as e:
            print(print(f"Error: {e}"))
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)

        # with open("embeddings.json", "w") as f:
        #     json.dump(embeddings, f, ensure_ascii=False, indent=4)
        return embeddings_all

    #* Query Mode
    #* Output:
    #*     vectors = [vector1, vector2, ... vectorN]
    if mode == 2:
        try:
            response = client.embeddings.create(
                model=model,
                input=text
            )
            if response and len(response.data):
                vectors = [item.embedding for item in response.data]
                return vectors
            else:
                raise ValueError("No data returned")
        except Exception as e:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)
