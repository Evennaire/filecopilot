from flask import Flask, request, send_file
import os
import json
import time
from database import store_to_db, load_from_db, clear_db
from milvus import store_to_db_milvus
from embedding import process_embedding
from readExcel import process_all_sheets
from graph_database import create_graph, get_all_src_file_names
from readWord import *
from search import *
from readPDF import *
from read_table import process_excel
from fill_form import fill_excel, fill_word
from search import get_answer
from search2 import get_answer2
# from flask_socketio import SocketIO
from flask_sockets import Sockets, Rule
from flask_cors import CORS
from readpdf_scanned import readpdf_scanned
from milvus import clear_db, get_index_from_milvus, set_milvus_index, delete_existing_vectors_by_metadata_id, init_db
from graph_database import clear_graphdb
import datetime

from gevent import monkey
monkey.patch_all()
import grpc.experimental.gevent as grpc_gevent
grpc_gevent.init_gevent()

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = './files/'
app.config['DEBUG'] = True

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# CORS(app, resources={r"/*": {"origins": "*"}})

# socketio = SocketIO(app)
CORS(app, resources={r"/*": {"origins": "*"}})
sockets = Sockets(app)
clients = {}

@sockets.route('/echo')
def echo_socket(ws):
    client_id = id(ws)  # 使用 WebSocket 对象的内存地址作为唯一标识
    clients[client_id] = ws
    print(f"New client connected: {client_id}")

    try:
        while not ws.closed:
            message = ws.receive()
            try:
                message_json = json.loads(message)
            except Exception as e:
                print(f"Error: socket消息解析错误，原消息：{message}")
                continue
            message_token = message_json['token']
            message_body = message_json['message']

            def response_method(token, response):
                response_obj = json.dumps({
                    "message": response,
                    "token": token
                })
                ws.send(response_obj)

            if message_token == 'chat_bot_query':
                chat_bot_query(message_body, response_method)
            elif message_token == 'init_file':
                handle_upload(message_body, response_method)
            elif message_token == 'ping':
                response_method('pong', '')
            elif message_token == 'log':
                frontend_log(message_body['content'])
    except Exception as e:
        print(e)
    finally:
        clients.pop(client_id, None)
        print(f"Client {client_id} disconnected.")

sockets.url_map.add(Rule('/echo', endpoint=echo_socket, websocket=True))

def frontend_log(log_content):
    timestamp = datetime.datetime.fromtimestamp(time.time()).strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] {log_content}\n"
    with open(os.path.join(record_dir, 'record.txt'), mode='a', encoding='utf-8') as f:
        f.write(log_line)

# @socketio.on('chat_bot_query')
def chat_bot_query(data, response_method):
    print("received: ", data)
    content = data['message']
    database_name = data['database_name']
    display_settings = data['display_settings']
    print(content, database_name)
    frontend_log("QUESTION, " + content)
    start_time = time.time()
    for progress_update in get_answer2(content, database_name, display_settings):
        print("sent: " + str(progress_update))
        response_method('chat_bot_answer_progress', progress_update)
    print(f"Query time: {time.time() - start_time} s")


# @sockets.route('/init_file')
def handle_upload(data, response_method):
    # files = data['files']
    local_paths = data['local_paths']
    database_name = data['database_name']

    file_cnt = len(local_paths)
    processed_cnt = 0

    for local_path in local_paths: #file_content不在socket里上传
        print("processing " + local_path)
        response_method('init_file_progress', {'progress': int(processed_cnt/file_cnt * 100),'message': local_path + "正在读取文件..."})
        local_path = local_path.replace("\\", "/")
        filename = os.path.basename(local_path)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print("file path in server: " + filepath)
        if os.path.exists(filepath):
        # with open(filepath, 'wb') as file:
        #     file.write(file_content)
        # print(f"File saved: {filepath}")
            for progress_message in process_file(filename, filepath, local_path, database_name):
                if progress_message['progress'] == 100:
                    res = progress_message['message']
                    break
                else:
                    response_method('init_file_progress', {'progress': int((0.8*progress_message['progress']/100+processed_cnt)/file_cnt * 100), 'message': local_path + " " + progress_message['message']})
                    pass

            if res:
                json_content, all_formulas_with_src, all_sheets_info = res
                response_method('init_file_progress', {'progress': int((0.8*(processed_cnt+1))/file_cnt * 100),'message': local_path + "读取完成，正在加入数据库..."})
                add_file_into_db(json_content, all_formulas_with_src, all_sheets_info, database_name)
            else:
                response_method('init_file_progress', {'progress': int(processed_cnt/file_cnt * 100), 'message': "Error: 文件格式错误，目前只支持xls, xlsx, docx, pdf"})
                break
        else:
            response_method('init_file_progress', {'progress': int(processed_cnt/file_cnt * 100), 'message': "Error: File not exists. might be deleted"})
            break

        processed_cnt += 1
        response_method('init_file_progress', {'progress': int(processed_cnt/file_cnt * 100), 'message': local_path + "已完成初始化"})



# @socketio.on('fill_file')
def fill_file(content):
    print("!!!!!!!!!!!!received: " + content)
    local_filepath = content.replace("\\", "/")
    filename = os.path.basename(local_filepath)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        # socketio.emit('fill_file_progress', {"progress": -1, "message":"Error: 文件未上传成功"})
        pass

    filled_file_path = ""
    if filename.endswith(".xlsx") or file_path.endswith(".xls"):
        # 处理xls格式为xlsx
        if(os.path.splitext(file_path)[1] == '.xls'):
            convert_xls_to_xlsx(file_path)
            os.remove(file_path)
            file_path +='x'

        # 填表，返回填好的文件路径
        for progress_update in fill_excel(file_path):
            # socketio.emit('fill_file_progress', progress_update)
            print("emit" + str(progress_update))
            if progress_update['progress'] == 100:
                filled_file_path = progress_update['message']
        
    elif filename.endswith(".docx"):
        output_path = os.path.splitext(file_path)[0] + "-生成-" + str(uuid4()) + os.path.splitext(file_path)[1]
        if not os.path.exists(output_path):
            for progress_update in fill_word(file_path, output_path):
                if progress_update['progress'] == 100:
                    break
                else:
                    print(progress_update)
                    # socketio.emit('fill_file_progress', progress_update)
        filled_file_path = output_path
    else:
        # socketio.emit('fill_file_progress', {"progress": -1, "message":"Error: 文件未上传成功"}
        pass

    # socket_send_file(filled_file_path)
    # socketio.emit('fill_file_progress', {'progress': 100, 'message': os.path.basename(filled_file_path.replace("\\", "/"))})



# @socketio.on('get_src_files_in_db')
# def get_src_files(data):
#     file_list = get_all_files_from_milvus()
#     # socketio.emit('get_src_files_in_db_answer', {"file_list": file_list})



def process_file(filename, file_path, local_path, database_name):
    if filename.endswith(".xlsx") or filename.endswith(".xls"):
        json_path = os.path.splitext(file_path)[0] + ".json"

        # 处理xls格式为xlsx
        if(os.path.splitext(file_path)[1] == '.xls'):
            convert_xls_to_xlsx(file_path)
            os.remove(file_path)
            file_path +='x'

        # 处理成json
        # process_res = process_all_sheets(file_path)
        all_sheets_data, all_formulas_with_src, all_sheets_info = process_excel(file_path, local_path, database_name)

        # 保存结果
        # with open(json_path, 'w', encoding='utf-8') as f:
        #     json.dump(all_sheets_data, f, ensure_ascii=False, indent=4)
        # print("\nExcel Process Results:")
        # print(process_res)
            
        yield {'progress': 100, 'message': [all_sheets_data, all_formulas_with_src, all_sheets_info]}
    elif filename.endswith(".docx"):
        excel_path = os.path.splitext(file_path)[0] + ".xlsx"
        json_path = os.path.splitext(file_path)[0] + ".json"

        # 处理成json
        # table_json = process_word_generate_excel(file_path, excel_path)
        table_json = []
        # table_json = None#get_table_content_to_json(file_path) # todo:用哪种方法得到表格数据？
        non_table_json = process_non_table_content(read_word_document(file_path)[0], file_path, local_path)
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
        
        yield {'progress': 100, 'message': [combined_json, [], []]}
    elif filename.endswith(".pdf"):
        tmpDir = r"./tmp/" # 转换为图片
        excel_path = os.path.splitext(file_path)[0] + ".xlsx"
        json_path = os.path.splitext(file_path)[0] + ".json"

        # # 处理成json(todo)
        # table_json = process_pdf_generate_excel(file_path, excel_path, local_path)
        # non_table_json = process_non_table_content(read_pdf(file_path), file_path, local_path)
        # combined_json = table_json + non_table_json


        # pdf转excel
        if not os.path.exists(excel_path):
            try:
                readpdf_scanned(file_path, tmpDir, excel_path)
            except:
                yield {'progress': 100, 'message': None}
        
        yield {'progress': 50, 'message': "PDF读取完成，正在理解表格..."}
        
        # if not os.path.exists(json_path):
        json_content, all_formulas_with_src, all_sheets_info = process_excel(excel_path, local_path, database_name)
        # 将 test.txt 中的内容写入 json 中 para 为 null 的地方
        # test.txt 是按行的文字格式
        # with open("test.txt", "r", encoding="utf-8") as f:
        #     file_content = f.readlines()
        #     cnt = 0
        #     for content in json_content:
        #         if not content["para"] and cnt < len(file_content):
        #             content["para"] = file_content[cnt]
        #             cnt += 1
        #? 将 json 中的 NaN 处理为 null
        json_str = json.dumps(json_content)
        while "NaN" in json_str:
            json_str = json_str.replace("NaN", "null")
        json_content = json.loads(json_str)

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_content, f, ensure_ascii=False, indent=4)
        # else:
        #     with open(json_path, 'r', encoding='utf-8') as f:
        #         json_content = json.load(f)

        # 删除暂存文件
        # if os.path.exists(file_path):
        #     os.remove(file_path)
        # if os.path.exists(excel_path):
        #     os.remove(excel_path)
        # if os.path.exists(json_path):
        #     os.remove(json_path)

        # 返回结果
        print("\PDF Process Results:")
        print(json_content)
        
        yield {'progress': 100, 'message': [json_content, all_formulas_with_src, all_sheets_info]}
    else:
        yield {'progress': 100, 'message': None}
    


def add_file_into_db(json_contents, all_formulas_with_src, all_sheets_info, database_name):
    t0 = time.time()

    # DBManager
    need_embedding_update = DBManager.update(json_contents, database_name)
    DBManager.update_formulas(all_formulas_with_src, database_name)
    for sheet_info in all_sheets_info:
        DBManager.add_sheet_info(*sheet_info, database_name)
    
    # add to vectordb
    ## 创建embeddig和metadata
    to_log_file(f"update results:\n{need_embedding_update}")
    embeddings = process_embedding(need_embedding_update, 1)
    to_log_file(f"len of embeddings: {len(embeddings)}", print_log=True)
    ## 删除已有的重复id（更新）
    metadatas = [item[2] for item in embeddings]
    delete_existing_vectors_by_metadata_id(metadatas, database_name)
    ## 加入新的embedding和id
    embedding_cnt = store_to_db_milvus(embeddings, database_name)
    to_log_file(f"Processed Embedding Count: {embedding_cnt}", print_log=True)

    # add to graphdb
    # create_graph(json_contents)

    to_log_file(f"total time of store to db: {time.time() - t0}", print_log=True)
    # return {"count": embedding_cnt}




# =============== HTTP ================

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"

@app.route("/intelligent/v1/report", methods=['POST'])
def report_http():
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
    
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)

    # 1 读取文件，从文件生成json（统一数据表示）
    # 1.1 生成excel

    if file_path.endswith(".pdf"):
        # 0. 清空数据库
        clear_db()
        clear_graphdb()

        # 1. 读取PDF
        tmpDir = r"./tmp/" # 转换为图片
        excel_path = os.path.splitext(file_path)[0] + ".xlsx"
        json_path = os.path.splitext(file_path)[0] + ".json"

        # 1.1 pdf转excel
        if not os.path.exists(excel_path):
            try:
                readpdf_scanned(file_path, tmpDir, excel_path)
            except:
                response['status'] = 400
                response['message'] = "Reading pdf failed"
                return response
    elif file_path.endswith(".xlsx"):
        # 0. 清空数据库
        clear_db()
        clear_graphdb()

        # 1. （不用读取PDF）
        excel_path = file_path
        json_path = os.path.splitext(file_path)[0] + ".json"
    
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls, docx and pdf"
        return response


    # 1.2 excel转json
    if not os.path.exists(json_path):
        json_content = process_excel(excel_path, "unknown", database_name)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_content, f, ensure_ascii=False, indent=4)
    else:
        with open(json_path, 'r', encoding='utf-8') as f:
            json_content = json.load(f)
    
    # 10min

    # 1.3 json加入数据库
    create_embedding(json_content)

    # 2 填写word模板
    input_path = "./files/盈利模板.docx"
    output_path = "./files/盈利模板-生成.docx"
    

    for progress_update in fill_word(input_path, output_path):
        if progress_update['progress'] == 100:
            break
        else:
            print(progress_update)
            # yield {'progress': , 'message': progress_update['message']} 


    # 删除暂存文件
    # if os.path.exists(file_path):
    #     os.remove(file_path)
    # if os.path.exists(excel_path):
    #     os.remove(excel_path)
    # if os.path.exists(json_path):
    #     os.remove(json_path)

    return send_file(output_path, as_attachment=True, mimetype='application/octet-stream')



@app.route("/processFile", methods=['POST'])
def processFile_http():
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
    
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)
    

    for progress_message in process_file(file.filename, file_path, local_path):
        if progress_message['progress'] == 100:
            res = progress_message['message']
            break
        else:
            print('init_file_progress', {'progress': int((0.8*progress_message['progress']/100+ processed_cnt)/file_cnt * 100), 'message': local_path + " " + progress_message['message']})
            pass

    if res:
        response['payload'] = res
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls, docx and pdf"
    
    return response



@app.route("/createEmbedding", methods=['POST'])
def create_embedding_http():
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
    res = create_embedding(json_contents)
    response['payload'] = res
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

# 获取数据库 index
@app.route("/getDatabase", methods=['POST'])
def get_db_index():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }
    
    indexes = get_index_from_milvus()
    response['payload'] = {
        "indexes": indexes
    }
    return response

# 设置当前数据库 index
@app.route("/setDatabase", methods=['POST'])
def set_db_index():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }
    
    index = request.form.get("index")
    if not index:
        response['status'] = 400
        response['message'] = "No index"
        return response
    
    # set_milvus_index(index)
    init_db(index)
    DBManager.load(index)
    print("created or loaded database ", index)

    response['payload'] = {
        "index": index,
    }
    return response


# 清空数据库
@app.route("/clearDatabase", methods=['POST'])
def clear_database():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    database_name = request.form.get("database_name")
    if not database_name:
        response['status'] = 400
        response['message'] = "No database_name"
        return response

    clear_db(database_name)
    # clear_graphdb()
    DBManager.clear(database_name)
    # DBManager.drop(database_name) # TODO: 区分清空和删除？

    response['payload'] = {
    }
    return response

# 获取源文件列表
@app.route("/getFileList", methods=['POST'])
def get_file_list():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }

    database_name = request.form.get("database_name")
    if not database_name:
        response['status'] = 400
        response['message'] = "No database_name"
        return response
    
    try:
        file_list = DBManager.get_all_file_list(database_name)
    except Exception as e:
        print(e)
        response['status'] = 400
        response['message'] = "与数据库的连接断开"
        return response
    response['payload'] = {
        "list": file_list
    }
    print(response)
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
    
    # if file.filename.endswith(".xlsx") or file.filename.endswith(".xls"):
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)
    print(file_path + " uploaded!")
    # 只保存文件，不进行别的操作，后续可先处理文件，优化体验
    return response
    
    # else:
    #     response['status'] = 400
    #     response['message'] = "Invalid file type. Currently we only support xlsx, xls filling"
    #     return response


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
    
    filename = os.path.basename(local_filepath.replace("\\", "/"))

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
        filled_file_path = ""
        for progress_update in fill_excel(file_path):
            # socketio.emit('fill_file_progress', progress_update)
            print("emit" + str(progress_update))
            if progress_update['progress'] == 100:
                filled_file_path = progress_update['message']
        
        # 返回结果
        return send_file(filled_file_path, as_attachment=True, mimetype='application/octet-stream')
    elif filename.endswith(".docx"):
        # input_path = "./files/盈利模板.docx"
        # output_path = "./files/盈利模板-生成.docx"
        output_path = os.path.splitext(file_path)[0] + "-生成-" + str(uuid4()) + os.path.splitext(file_path)[1]
        for progress_update in fill_word(file_path, output_path):
            if progress_update['progress'] == 100:
                break
            else:
                print(progress_update)
                # yield {'progress': , 'message': progress_update['message']} 

        return send_file(output_path, as_attachment=True, mimetype='application/octet-stream')
    
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls filling"
        return response


@app.route("/downloadFile", methods=['POST'])
def download_file():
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
    
    filename = os.path.basename(local_filepath.replace("\\", "/"))

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        response['status'] = 400
        response['message'] = "File not exists. might be deleted"
        return response

    return send_file(file_path, as_attachment=True, mimetype='application/octet-stream')

# 若不带后缀，默认后缀为xlsx
from db_manager import DBManager
@app.route("/getAllDataByFilename", methods=['GET'])
def get_all_data_by_filename():
    # 从请求中获取文件名
    filename = request.args.get('filename')
    database_name = request.args.get("database_name")

    # 检查文件名是否提供
    if not filename:
        return {
            'status': 400,
            'message': 'Bad request: File name is required.',
            'payload': {}
        }, 400
    res = DBManager.get_all_data_by_filename(filename, database_name)
    if not res:
        return {
            'status': 404,
            'message': 'Not found: File not found.',
            'payload': {}
        }, 404
    response = {
        'status': 200,
        'message': "success",
        'payload': res
    }
    return response

@app.route("/getTableDataByFilename", methods=['GET'])
def get_table_data_by_filename():
    # 从请求中获取文件名
    filename = request.args.get('filename') 
    database_name = request.args.get("database_name")
    # 检查文件名是否提供
    if not filename:
        return {
            'status': 400,
            'message': 'Bad request: File name is required.',
            'payload': {}
        }, 400
    res = DBManager.get_table_data_by_filename(filename, database_name)
    if not res:
        return {
            'status': 404,
            'message': 'Not found: File not found.',
            'payload': {}
        }, 404
    response = {
        'status': 200,
        'message': "success",
        'payload': res
    }
    return response

@app.route("/getDataById", methods=['GET'])
def get_data_by_id():
    id = request.args.get('id') 
    database_name = request.args.get("database_name")
    if not id:
        return {
            'status': 400,
            'message': 'Bad request: ID is required.',
            'payload': {}
        }, 400
    res = DBManager.get_data_by_id(id, database_name)
    if not res:
        return {
            'status': 404,
            'message': 'Not found: Invalid ID.',
            'payload': {}
        }, 404
    response = {
        'status': 200,
        'message': "success",
        'payload': res
    }
    return response

@app.route("/getDataBySrc", methods=['POST'])
def get_data_by_src():
    print("src json:", request.json)
    json_data = request.json

    # 检查是否存在 src 字段
    if 'src' not in json_data:
        return {
            'status': 400,
            'message': 'Bad request: json of src is required.',
            'payload': {}
        }, 400

    # 检查是否存在 database_name 字段
    if 'database_name' not in json_data:
        return {
            'status': 400,
            'message': 'Bad request: database_name is required.',
            'payload': {}
        }, 400

    res = DBManager.get_data_by_src(json_data['src'], json_data['database_name'])
    if not res:
        return {
            'status': 404,
            'message': 'Not found: Invalid.',
            'payload': {}
        }, 404
    response = {
        'status': 200,
        'message': "success",
        'payload': res
    }
    return response

# 若要以其他方式获取数据，可以参考上方，调用DBManager的函数

@app.route("/getTableQuick", methods=['GET'])
def get_table_quick():
    filename = request.args.get('filename')
    database_name = request.args.get("database_name")
    if not filename:
        return {
            'status': 400,
            'message': 'Bad request: File name is required.',
            'payload': {}
        }, 400
    
    if len(filename.split(".")) == 1: # 如果没有后缀
        filename += ".xlsx" # 默认后缀为xlsx
    res = DBManager.get_quick_data_by_filename(filename, database_name)
    response = {
        'status': 200,
        'message': "success",
        'payload': res
    }
    return response

@app.route("/getSrcFile", methods=['GET'])
def get_src_files_in_db():
    filename = request.args.get('filename')
    if not filename:
        return {
            'status': 400,
            'message': 'Bad request: File name is required.',
            'payload': {}
        }, 400
    
    if len(filename.split(".")) == 1: # 如果没有后缀
        filename += ".xlsx" # 默认后缀为xlsx
    # 直接从files/文件夹中获取文件
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        return {
            'status': 404,
            'message': 'Not found: File not found.',
            'payload': {}
        }, 404
    return send_file(file_path, as_attachment=True, mimetype='application/octet-stream')

@app.route("/getChatHistory", methods=['GET'])
def get_chat_history():
    database_name = request.args.get("database_name")
    if not database_name:
        return {
            'status': 400,
            'message': 'Bad request: database_name is required.',
            'payload': {}
        }, 400
    res = DBManager.get_chat_history(database_name)
    print("get chat history:", len(res), "records")
    response = {
        'status': 200,
        'message': "success",
        'payload': res
    }
    return response

# 清空聊天历史
@app.route("/clearChatHistory", methods=['POST'])
def clear_chat_history():
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }
    database_name = request.form.get("database_name")
    if not database_name:
        response['status'] = 400
        response['message'] = "No database_name"
    else:
        DBManager.clear_chat_history(database_name)
    return response

@app.route("/addChatRecords", methods=['POST'])
def add_chat_records():
    # print("src json:", request.json)
    json_data = request.json

    # 检查是否存在 messages 字段
    if 'messages' not in json_data:
        return {
            'status': 400,
            'message': 'Bad request: messages is required.',
            'payload': {}
        }, 400

    # 检查是否存在 database_name 字段
    if 'database_name' not in json_data:
        return {
            'status': 400,
            'message': 'Bad request: database_name is required.',
            'payload': {}
        }, 400

    DBManager.add_chat_records(json_data['database_name'], json_data['messages'])
    response = {
        'status': 200,
        'message': "success",
        'payload': {}
    }
    return response

if __name__ == "__main__":
    # app.run(host='127.0.0.1', port=5000)
    from gunicorn.app.base import BaseApplication

    class Application(BaseApplication):
        def __init__(self, app, options=None):
            self.options = options or {}
            self.application = app
            super(Application, self).__init__()

        def load_config(self):
            config = {key: value for key, value in self.options.items()
                      if key in self.cfg.settings and value is not None}
            for key, value in config.items():
                self.cfg.set(key.lower(), value)

        def load(self):
            return self.application
        

    options = {
        # 'bind': '0.0.0.0:5050',
        # 'workers': 2,
        # 'timeout': 6000,
        # 'worker_class': 'geventwebsocket.gunicorn.workers.GeventWebSocketWorker'
    }

    Application(app, options).run()
