from typing import List, Dict, Tuple

import json
import openai
from utils import *

LOG_FILE = 'api.log'

def process_embedding(text, mode: int, model: str ="text-embedding-ada-002") -> Dict[str, List]:
    openai.api_key = global_api_key

    #* Triple Mode
    #* Output:
    #*     embeddings = [(content1, vector1), (content2, vector2), ... (contentN, vectorN)]
    if mode == 0:
        embeddings = []
        contents = []
        vectors = []
        for triple in text:
            content = str(triple)
            contents.append(content)
        try:
            response = openai.Embedding.create(
                model=model,
                input=contents
            )
            if response and 'data' in response and len(response['data']):
                vectors = [item['embedding'] for item in response['data']]
                assert len(vectors) == len(contents)
                embeddings = list(zip(contents, vectors))
            else:
                raise ValueError("No data returned")
        except Exception as e:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)
        return embeddings

    #* Excel or Word Mode
    #* Output:
    #*     embeddings = [(content1, vector1), (content2, vector2), ... (contentN, vectorN)]
    if mode == 1:
        embeddings = []
        contents = []
        vectors = []
        for sheet in text:
            if sheet["para"] is not None:
                content = str(sheet["para"])
                contents.append(content)
        try:
            response = openai.Embedding.create(
                model=model,
                input=contents
            )
            if response and 'data' in response and len(response['data']):
                vectors = [item['embedding'] for item in response['data']]
                assert len(vectors) == len(contents)
                embeddings = list(zip(contents, vectors))
            else:
                raise ValueError("No data returned")
        except Exception as e:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                print(f"Error: {e}", file=f)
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
