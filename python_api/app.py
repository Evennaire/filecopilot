from flask import Flask, request, send_file
import os
import json
import time
from database import store_to_db, load_from_db, clear_db
from embedding import process_embedding
from readExcel import process_all_sheets
from graph_database import create_graph
from readWord import *
from search import *
from readPDF import *
from form_fill import fill_excel, process_excel
from search import get_answer
from search2 import get_answer2
from flask_socketio import SocketIO

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = './files/'
app.config['DEBUG'] = True

# CORS(app, resources={r"/*": {"origins": "*"}})

socketio = SocketIO(app)



# @socketio.on('start_function')
# def handle_start_function(data):
#     for progress_update in long_running_function():
#         socketio.emit('progress', progress_update)
#         # 检查是否需要用户输入
#         if needs_user_input(progress_update):
#             socketio.emit('request_input', {})
#             # 等待用户输入

# def long_running_function():
#     # 函数实现，yield 进度更新
#     yield {'progress': 50, 'message': 'Halfway there...'}

# def needs_user_input(progress_update):
#     # 根据进度决定是否请求用户输入
#     return True  # 或根据实际情况修改



@socketio.on('chat_bot_query')
def chat_bot_query(content):
    print("received: " + content)
    start_time = time.time()
    for progress_update in get_answer2(content):
        socketio.emit('chat_bot_answer_progress', progress_update)
    print(f"Query time: {time.time() - start_time} s")
    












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

    local_path = request.form.get("filepath")
    if not local_path:
        response['status'] = 400
        response['message'] = "No local filepath"
        return response
    
    if file.filename.endswith(".xlsx") or file.filename.endswith(".xls"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        json_path = os.path.splitext(file_path)[0] + ".json"
        file.save(file_path)

        # 处理xls格式为xlsx
        if(os.path.splitext(file_path)[1] == '.xls'):
            convert_xls_to_xlsx(file_path)
            os.remove(file_path)
            file_path +='x'

        # 处理成json
        # process_res = process_all_sheets(file_path)
        process_res = process_excel(file_path, local_path)
        
        # 删除暂存文件
        # if os.path.exists(file_path):
        #     os.remove(file_path)

        # 返回结果
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(process_res, f, ensure_ascii=False, indent=4)
        # print("\nExcel Process Results:")
        # print(process_res)
        response['payload'] = process_res
        return response
    elif file.filename.endswith(".docx"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        excel_path = os.path.splitext(file_path)[0] + ".xlsx"
        json_path = os.path.splitext(file_path)[0] + ".json"
        file.save(file_path)

        # 处理成json
        table_json = process_word_generate_excel(file_path, excel_path)
        # table_json = None#get_table_content_to_json(file_path) # todo:用哪种方法得到表格数据？
        non_table_json = process_non_table_content(read_word_document(file_path), file_path)
        # print(non_table_json)
        combined_json = table_json + non_table_json
        
        # 删除暂存文件
        if os.path.exists(file_path):
            os.remove(file_path)
        # if os.path.exists(excel_path):
        #     os.remove(excel_path)
        # if os.path.exists(json_path):
        #     os.remove(json_path)

        # 返回结果
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(combined_json, f, ensure_ascii=False, indent=4)
        print("\nWord Process Results:")
        print(combined_json)
        
        response['payload'] = combined_json
        return response
    elif file.filename.endswith(".pdf"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        excel_path = os.path.splitext(file_path)[0] + ".xlsx"
        json_path = os.path.splitext(file_path)[0] + ".json"
        file.save(file_path)

        # 处理成json(todo)
        table_json = [] #process_pdf_generate_excel(file_path, excel_path)
        non_table_json = process_non_table_content(read_pdf(file_path), file_path)
        combined_json = table_json + non_table_json

        # 删除暂存文件
        if os.path.exists(file_path):
            os.remove(file_path)
        # if os.path.exists(excel_path):
        #     os.remove(excel_path)
        # if os.path.exists(json_path):
        #     os.remove(json_path)

        # 返回结果
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(combined_json, f, ensure_ascii=False, indent=4)
        print("\PDF Process Results:")
        print(combined_json)
        
        response['payload'] = combined_json
        return response
        
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls, docx and pdf"
        return response



@app.route("/createEmbedding", methods=['POST'])
def create_embedding():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    contents = request.form.get("stringList")
    if not contents:
        response['status'] = 400
        response['message'] = "No content"
        return response

    json_contents = json.loads(contents)
    # file_name, file_path = json_contents[0]["file"]["name"], json_contents[0]["file"]["path"]

    t0 = time.time()
    
    create_graph(json_contents)
    embeddings = process_embedding(json_contents, 1)
    print(f"len of embeddings: {len(embeddings)}")
    embedding_cnt = store_to_db(embeddings)
    print("Processed Embedding Count: ", embedding_cnt)

    print(f"total time of store to db: {time.time() - t0}")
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
    answer = get_answer2(content)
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



@app.route("/uploadFile", methods=['POST'])
def upload_file():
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
        file.save(file_path)

        # 只保存文件，不进行别的操作，后续可先处理文件，优化体验
        return response
    
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls filling"
        return response


@app.route("/fillFile", methods=['POST'])
def fill_table():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    local_filepath = request.form.get("filepath")
    if not local_filepath:
        response['status'] = 400
        response['message'] = "No file path"
        return response
    
    filename = os.path.basename(local_filepath)

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        response['status'] = 400
        response['message'] = "File not exists. might be deleted"
        return response

    if filename.endswith(".xlsx") or file_path.endswith(".xls"):
        # 处理xls格式为xlsx
        if(os.path.splitext(file_path)[1] == '.xls'):
            convert_xls_to_xlsx(file_path)
            os.remove(file_path)
            file_path +='x'

        # 填表，返回填好的文件路径
        filled_file_path = fill_excel(file_path)
        
        # 返回结果
        return send_file(filled_file_path, as_attachment=True, mimetype='application/octet-stream')
    
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls filling"
        return response



if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000)
