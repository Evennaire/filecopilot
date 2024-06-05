# -*- coding: UTF-8 -*-
# from openai import OpenAI
import openai
import re
import tiktoken
import pandas as pd
import os
import time
import requests
import json
import sys
import concurrent.futures
from uuid import uuid4
# from openai import AzureOpenAI

log_dir = './logs/'
if not os.path.exists(log_dir):
    os.mkdir(log_dir)

global_api_key = "REMOVED_SECRET"
global_api_key_azure = "REMOVED_SECRET"
global_endpoint_azure = "https://pcg-east-us-2.openai.azure.com/"

openai.api_key = global_api_key
# client = AzureOpenAI(
#     api_key=global_api_key_azure,
#     api_version="2023-12-01-preview",
#     azure_endpoint = global_endpoint_azure,
# )
# client = OpenAI(
#     # This is the default and can be omitted
#     api_key=global_api_key,
# )


#pinecone_api_key = "REMOVED_SECRET" # csx
# pinecone_api_key = "REMOVED_SECRET" # 英诺yyw evenyin59@gmail.com
pinecone_api_key = "REMOVED_SECRET" # Project yyw yin_yw0509@163.com
# pinecone_api_key = "REMOVED_SECRET" # ywt
# pinecone_api_key = "REMOVED_SECRET" # ywt2
pinecone_index_name = "filecopilot"

# By csx:
# neo4j_uri = "bolt://localhost:7687"
# neo4j_auth = ("neo4j", "REMOVED_SECRET")

# 英诺yyw: yinyw21@tsinghua.edu.cn
# neo4j_uri = "neo4j+s://c3fd6c18.databases.neo4j.io:7687"
# neo4j_auth = ("neo4j", "REMOVED_SECRET")

# By ywt:
# neo4j_uri = "neo4j+s://27a69d31.databases.neo4j.io:7687"
# neo4j_auth = ("neo4j", "REMOVED_SECRET")

# # Project:
# neo4j_uri = "neo4j+s://558ee9c4.databases.neo4j.io:7687"
# neo4j_auth = ("neo4j", "REMOVED_SECRET")


### 服务器上的数据库

# local (download COMMUNITY from https://neo4j.com/deployment-center/ and deploy)
# neo4j_uri = "neo4j://localhost:7687"
# neo4j_auth = ("neo4j", "REMOVED_SECRET")

# neo4j图数据库只有一个，demo的话数据混在一起存储暂不影响，如果需要另开数据库需要在服务器上设置
neo4j_uri = "neo4j://175.27.154.12:7687"
neo4j_auth = ("neo4j", "REMOVED_SECRET")

# milvus向量数据库可以开多个
# milvus_host = "127.0.0.1" # 本地
milvus_host="101.6.41.93" # 实验室服务器
milvus_port = "19530"
# test: 富佳数据
# 可以再开别的数据库，比如yn: 英诺数据
# milvus_collection_name = "test"

# milvus线上数据库
milvus_endpoint = 'https://in03-39d04ab79f9ffc7.api.gcp-us-west1.zillizcloud.com'
milvus_token = 'REMOVED_SECRET'

is_milvus_server = True # True: 用服务器数据库；False: 万一服务器挂了用zilliz在线数据库


global_parallel = False

def construct_system(text):
    return construct_text("system", text)

def construct_text(role, text):
    return {"role": role, "content": text}

def construct_user(text):
    return construct_text("user", text)

def construct_assistant(text):
    return construct_text("assistant", text)

def get_response_info_str(response):
    model = response["model"]
    prompt_tokens = response["usage"]["prompt_tokens"]
    completion_tokens = response["usage"]["completion_tokens"]
    return f"[GPT]: Model: {model}, Prompt tokens: {prompt_tokens}, Completion tokens: {completion_tokens}"

# 批量执行，data_list: [(system, history), ]
def gpt4s_bulk(data_list, parallel=True, model="gpt-4-1106-preview", temperature=0.2, top_p=0.1, response_format=None):
    res_list = [None] * len(data_list)
    t0 = time.time()

    if parallel:
        # 并发异步请求
        # Using ThreadPoolExecutor to send requests in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(data_list)) as executor:
            # Create a future for each POST request
            futures_to_indices = {executor.submit(gpt4_parallel_api, data[0], data[1], 1, model, temperature, top_p, response_format):i for i, data in enumerate(data_list)}
            # Wait for all futures to complete and get their results
            for future in concurrent.futures.as_completed(futures_to_indices):
                index = futures_to_indices[future]
                try:
                    response_data = future.result()
                    print(f"response of future {index} : {str(response_data)[:100]}")  # Or process the response data as needed
                    res_list[index] = response_data
                except Exception as e:
                    print(f"Request failed: {e}")
                    res_list[index] = None
    else:
        # 同步串行
        res_list = []
        for data in data_list:
            response = gpt4_api(data[0], data[1], model=model, temperature=temperature, top_p=top_p, response_format=response_format)
            res_list.append(response)

    total_time = time.time() - t0
    print(f"Total time for all requests to complete: {total_time} seconds")
    if None in res_list:
        raise Exception
    return res_list

def gpt4_parallel_api(system, history, parallel=1, model="gpt-4-1106-preview", temperature=0.2, top_p=0.1, response_format=None):
    url = "https://www.ijiaodui.com/scheduler/check/v1/"
    data = {
        "algo_para": {
            "model": model,
            "temperature": temperature, 
            "top_p": top_p,
            "response_format": response_format,
            "max_wait_time": 600000
        },
        "parallel": parallel,
        "text": [construct_system(system), *history],
        "type": 1088
    }
    print("sending request " + str(data)[:200] + "...")
    # Set headers indicating that the request body is JSON
    headers = {'Content-Type': 'application/json'}

    # Send the POST request
    response = requests.post(url, data=json.dumps(data), headers=headers)

    # Check if the request was successful
    if response.status_code == 200:
        print("Success!")
        # Process the response if needed
        # print(response.json())
    else:
        print("Failed to send POST request:")
        print(response.json())
    return response.json()['result'][0]


def gpt4_api(system, history, model="gpt-4-1106-preview", temperature=0.2, top_p=0.1, response_format=None):
    """ 返回str，参数为str,List """
    try:  # gpt-4-1106-preview: Returns a maximum of 4,096 output tokens. CONTEXT WINDOW 128,000 tokens
        print("[GPT]: calling gpt4... prompt: " + str([construct_system(system), *history])[:100] + "...")
        to_log_file("[GPT]: calling gpt4... prompt: " + str([construct_system(system), *history]))
        response = openai.ChatCompletion.create(
            model=model, 
            messages=[construct_system(system), *history],
            temperature=temperature,
            top_p=top_p,
            response_format=response_format
        )
        # response_content = response.choices[0].message.content
        response_content = response["choices"][0]["message"]["content"]
        print("[GPT]: response from gpt4: " + str(response_content)[:100] + "...")
        print(get_response_info_str(response))
        to_log_file("[GPT]: response from gpt4: " + str(response_content))
        to_log_file(get_response_info_str(response))

        return response_content
    # except openai.error.ServiceUnavailableError:
    #     print('The server is overloaded or not ready yet. Please try again later.')
    #     return None
    except Exception as e:
        print(f'Unexpected error occurred: {e}')
        return None

def gpt4_api_logprobs(system, history, model="gpt-4-1106-preview", temperature=0.2, top_p=0.1):
    """ 返回str，参数为str,List """
    try:  # gpt-4-1106-preview: Returns a maximum of 4,096 output tokens. CONTEXT WINDOW 128,000 tokens
        print("[GPT]: calling gpt4... prompt: " + str([construct_system(system), *history])[:100] + "...")
        response = openai.ChatCompletion.create(
            model=model, 
            messages=[construct_system(system), *history],
            temperature=temperature,
            top_p=top_p,
            logprobs=True
        )
        print("[GPT]: response from gpt4: " + str(response)[:100] + "...")
        tokens = []
        probs = []
        for token in response["choices"][0]["logprobs"]["content"]:
            tokens.append(token['token'])
            probs.append(round(10**token['logprob'], 2))
        
        response_content = response["choices"][0]["message"]["content"]

        return response_content, list(zip(tokens, probs))
    # except openai.error.ServiceUnavailableError:
    #     print('The server is overloaded or not ready yet. Please try again later.')
    #     return None
    except Exception as e:
        print(f'Unexpected error occurred: {e}')
        return None
    
def turbo_api(system, history, model="gpt-35-turbo", temperature=0,
            top_p=0.1):
    """ 返回str，参数为str,List """
    try:
        print("[GPT]: calling gpt3.5... " + str([construct_system(system), *history])[:50] + "...")
        to_log_file("[GPT]: calling gpt3.5... " + str([construct_system(system), *history])[:50] + "...")
        response = openai.ChatCompletion.create(
            model=model, 
            messages=[construct_system(system), *history],
            temperature=temperature,
            top_p=top_p,)
        # response_content = response.choices[0].message.content
        response_content = response["choices"][0]["message"]["content"]
        print("[GPT]: response from gpt3.5: " + str(response_content)[:50] + "...")
        to_log_file("[GPT]: response from gpt3.5: " + str(response_content))
        return response_content
    # except openai.error.ServiceUnavailableError:
    #     print('The server is overloaded or not ready yet. Please try again later.')
    #     return None
    except Exception as e:
        print(f'Unexpected error occurred: {e}')
        return None
    
def extract_code_segment(text):
    pattern = r'new_data\s*=\s*\{.*?\}'
    match = re.search(pattern, text, re.DOTALL)  # re.DOTALL使.匹配包括换行在内的所有字符
    if match:
        return match.group()
    return None

def count_tokens(text="", model="gpt-4"):
    """计算token个数"""
    encoder = tiktoken.encoding_for_model(model)
    return len(encoder.encode(text))

def extract_bracket_content(text):
    # 使用正则表达式匹配第一个 '{' 到最后一个 '}' 之间的内容
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return match.group(0)
    else:
        return "No match found"

def convert_xls_to_xlsx(src_file_path):
    base_name = os.path.splitext(src_file_path)[0]
    dest_file_path = base_name + '.xlsx'
    xls = pd.read_excel(src_file_path, sheet_name=None)

    # 使用 Pandas 的 ExcelWriter 和 openpyxl 引擎保存为 xlsx
    with pd.ExcelWriter(dest_file_path, engine='openpyxl') as writer:
        for sheet_name, df in xls.items():
            # 遍历所有列名
            df.columns = [col if "Unnamed" not in col else '' for col in df.columns]
            # 遍历除了列名外的每个单元格
            for col in df.columns:
                df[col] = df[col].apply(lambda x: '' if isinstance(x, str) and 'Unnamed' in x else x)
            df.to_excel(writer, sheet_name=sheet_name, index=False)
    print(f"Converted '{src_file_path}' to '{dest_file_path}'")

log_time = None
def to_log_file(log, tag=None, print_log=False):
    # 静态变量，全局唯一，记录时间，格式 yymmdd_hhmmss
    global log_time
    if not log_time:
        log_time = time.strftime("%y%m%d_%H%M%S", time.localtime())
    if not tag:
        # tag = os.path.splitext(os.path.basename(__file__))[0]
        tag = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    if print_log:
        print(log)
    with open(os.path.join(log_dir, f"log_{tag}_{log_time}.log"), 'a', encoding='utf-8') as f:
        f.write(str(log) + '\n')

def log_step_time(start_time, step_name, log_tag=None):
    log_str = f"[Time Used]: [{step_name}] {time.time() - start_time}s"
    to_log_file(log_str, log_tag, print_log=True)
    return time.time()

if __name__ == "__main__":
    # res = gpt4_parallel("你好",[], 1)
    # print(res)

    data_list = [
        ("你好，请回答1+1=？", []), 
        ("你好，请回答5+6=？", []), 
        ("你好，请回答10+10=？", []), 
        ("你好，请回答10+20=？", []),
    ] 

    res = gpt4s_bulk(data_list)
    print(res)
    

    