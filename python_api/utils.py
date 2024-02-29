# -*- coding: UTF-8 -*-
import openai
import re
import tiktoken
import pandas as pd
import os
import time

log_dir = './logs/'
if not os.path.exists(log_dir):
    os.mkdir(log_dir)

global_api_key = "REMOVED_SECRET"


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
milvus_host = "175.27.154.12"
milvus_port = "19530"
# test: 富佳数据
# 可以再开别的数据库，比如yn: 英诺数据
milvus_collection_name = "zhongchengxin"

def construct_system(text):
    return construct_text("system", text)

def construct_text(role, text):
    return {"role": role, "content": text}

def construct_user(text):
    return construct_text("user", text)

def construct_assistant(text):
    return construct_text("assistant", text)

def gpt4_api(system, history, model="gpt-4-1106-preview", temperature=0.2, top_p=0.1, response_format=None):
    """ 返回str，参数为str,List """
    # api_key = os.getenv('OPENAI_API_KEY')
    openai.api_key = global_api_key

    try:  # gpt-4-1106-preview: Returns a maximum of 4,096 output tokens. CONTEXT WINDOW 128,000 tokens
        print("[GPT]: calling gpt4... prompt: " + str([construct_system(system), *history])[:100] + "...")
        to_log_file("fill", "[GPT]: calling gpt4... prompt: " + str([construct_system(system), *history]))
        response = openai.ChatCompletion.create(
            model=model, 
            messages=[construct_system(system), *history],
            temperature=temperature,
            top_p=top_p,
            response_format=response_format
        )
        print("[GPT]: response from gpt4: " + str(response['choices'][0]['message']['content'])[:100] + "...")
        to_log_file("fill", "[GPT]: response from gpt4: " + str(response['choices'][0]['message']['content']))

        return response['choices'][0]['message']['content']
    except openai.error.ServiceUnavailableError:
        print('The server is overloaded or not ready yet. Please try again later.')
        return None
    except Exception as e:
        print(f'Unexpected error occurred: {e}')
        return None

def gpt4_api_logprobs(system, history, model="gpt-4-1106-preview", temperature=0.2, top_p=0.1):
    """ 返回str，参数为str,List """
    # api_key = os.getenv('OPENAI_API_KEY')
    openai.api_key = global_api_key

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
        for token in response['choices'][0]['logprobs']['content']:
            tokens.append(token['token'])
            probs.append(round(10**token['logprob'], 2))

        return response['choices'][0]['message']['content'], list(zip(tokens, probs))
    except openai.error.ServiceUnavailableError:
        print('The server is overloaded or not ready yet. Please try again later.')
        return None
    except Exception as e:
        print(f'Unexpected error occurred: {e}')
        return None
    
def turbo_api(system, history, model="gpt-3.5-turbo-16k-0613"):
    """ 返回str，参数为str,List """
    openai.api_key = global_api_key

    try:
        print("[GPT]: calling gpt3.5... " + str([construct_system(system), *history])[:50] + "...")
        to_log_file("fill", "[GPT]: response from gpt3.5: " + str(response['choices'][0]['message']['content']))
        response = openai.ChatCompletion.create(model=model, messages=[construct_system(system), *history])
        print("[GPT]: response from gpt3.5: " + str(response['choices'][0]['message']['content'])[:50] + "...")
        to_log_file("fill", "[GPT]: response from gpt3.5: " + str(response['choices'][0]['message']['content']))
        return response['choices'][0]['message']['content']
    except openai.error.ServiceUnavailableError:
        print('The server is overloaded or not ready yet. Please try again later.')
        return None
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
def to_log_file(type, log):
    # 静态变量，全局唯一，记录时间，格式 yymmdd_hhmmss
    global log_time
    if not log_time:
        log_time = time.strftime("%y%m%d_%H%M%S", time.localtime())
    with open(os.path.join(log_dir, f"log_{type}_{log_time}.log"), 'a', encoding='utf-8') as f:
        f.write(str(log) + '\n')

if __name__ == "__main__":
    res = gpt4_api_logprobs("你好",[])
    print(res)