from flask import Flask, request
import os
import json
import time
from database import store_to_db, load_from_db, clear_db
from embedding import process_embedding
from readExcel import process_all_sheets
from json_to_triple import convert_json_file_to_triples
from graph_database import add_nodes
from readWord import *
from query import *

from search import get_answer

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = '.'
app.config['DEBUG'] = True

# CORS(app, resources={r"/*": {"origins": "*"}})

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"


"""
input: file
output: structured file content as dict, with [sheet name] or [word file name] as key
[
    {
        "file": { "name": "高一三班名单.xlsx", "path": "" },
        "para": {
            "filename": "", // filename + sheet 
            "姓名": "张三", 
            "学号": "xxx",
            "住址": "xxxx"
            ...
        },
        "nodes": [ // 识别出有哪些实体
            ["张三", "rdf:type", "学生"], // 增加一个node, name为张三(name是指节点的name,如果增加一个产品也是name为吸尘器)
        ],
        "properties": [ // 识别出实体有哪些属性
            ["张三", "学号", "xxx"], // 为node增加一个属性
            ["张三", "住址", "xxxx"], // 为node增加一个属性
            ..
        ]
        "relations": [ // 识别出实体之间有什么关系
            ["高一三班", "学生", "张三"], // 增加一个relationship
        ]
    },
    { },
    ...
    {
        "file": { "name": "高一三班名单.xlsx", "path": "" },
        "para": null, // null代表不属于任何para
        "nodes": [
            ["高一三班", "rdf:type", "班级"]
        ],
        "properties":[],
        "relations":[]
    }
]
items will be embedded and added to vector db
"""
@app.route("/processFile", methods=['POST'])
def read_file():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    if 'file' not in request.files:
        response['status'] = 400
        response['message'] = "No file part"
        return response

    file = request.files['file']

    if file.filename == '':
        response['status'] = 400
        response['message'] = "No selected file"
        return response
    
    if file.filename.endswith(".xlsx") or file.filename.endswith(".xls"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        json_path = os.path.splitext(file_path)[0] + ".json"

        file.save(file_path)

        if(os.path.splitext(file_path)[1] == '.xls'):
            convert_xls_to_xlsx(file_path)
            os.remove(file_path)
            file_path +='x'
        process_res = process_all_sheets(file_path)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(process_res, f, ensure_ascii=False, indent=4)
        # triples = convert_json_file_to_triples(json_path)
        # add_nodes(triples)

        # print("\nExcel Triples:\n")
        # print(triples)
        print("\nExcel Res:\n")
        print(process_res)

        if os.path.exists(file_path):
            os.remove(file_path)
        # if os.path.exists(json_path):
        #     os.remove(json_path)
        
        response['payload'] = process_res
        return response
    elif file.filename.endswith(".docx"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)

        json_path = os.path.splitext(file_path)[0] + ".json"
        excel_path = os.path.splitext(file_path)[0] + ".xlsx"

        json_res = process_word_generate_excel(file_path, excel_path)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_res, f, ensure_ascii=False)
        triples = convert_json_file_to_triples(json_path)
        add_nodes(triples)

        print("\nWord Triples:\n")
        print(triples)
        print("\nWord Res:\n")
        print(json_res)

        process_non_table_content = get_non_table_content(file_path)
        process_json_table_content = get_table_content_to_json(file_path)

        if os.path.exists(file_path):
            os.remove(file_path)
        if os.path.exists(excel_path):
            os.remove(excel_path)
        if os.path.exists(json_path):
            os.remove(json_path)

        # todo
        if process_json_table_content == None:
            response['payload'] = json_res
        else:
            response['payload'] = {"word": [process_json_table_content]}
        return response
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls, docx"
        return response


@app.route("/processFileWithoutGPT", methods=['POST'])
def read_file_without_gpt():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    if 'file' not in request.files:
        response['status'] = 400
        response['message'] = "No file part"
        return response

    file = request.files['file']

    if file.filename == '':
        response['status'] = 400
        response['message'] = "No selected file"
        return response
    
    if file.filename.endswith(".xlsx"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)

        file.save(file_path)
        df = read_all_sheets_without_gpt(file_path)
        process_res = df.to_json()
        print(process_res)

        if os.path.exists(file_path):
            os.remove(file_path)
        
        response['payload'] = process_res
        return response
    elif file.filename.endswith(".docx"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)

        document_ordered_content = read_word_document(file_path)

        if os.path.exists(file_path):
            os.remove(file_path)

        response['payload'] = document_ordered_content
        return response
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, docx"
        return response


@app.route("/createEmbedding", methods=['POST'])
def create_embedding():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    contents = request.form.get("stringList")
    file_name = request.form.get("name")
    if not contents or not file_name:
        response['status'] = 400
        response['message'] = "No content"
        return response

    json_contents = json.loads(contents)
    # print(json_contents)
    embeddings = process_embedding(json_contents, 1)
    embedding_cnt = store_to_db(file_name, embeddings)
    print("Processed embedding count: ", embedding_cnt)
    response['payload'] = {
        "count": embedding_cnt
    }
    return response


@app.route("/queryAgent", methods=['POST'])
def query_agent():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    content = request.form.get("string")
    if not content:
        response['status'] = 400
        response['message'] = "No content"
        return response


    # answer = answer_query(content)

    start_time = time.time()
    answer = get_answer(content)
    print(f"Query time: {time.time() - start_time} s")


    response['payload'] = {
        "answer": answer
    }
    print(response)
    return response

@app.route("/clearDatabase", methods=['POST'])
def clear_database():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    clear_db()

    response['payload'] = {
    }
    return response

if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000)
