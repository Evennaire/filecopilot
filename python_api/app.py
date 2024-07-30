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
from db_manager import DBManager
from graph_database import clear_graphdb
import datetime
import traceback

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
        print(traceback.format_exc())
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
    question_id = data['questionId']
    print(content, database_name)
    frontend_log("QUESTION, " + content)
    start_time = time.time()
    for progress_update in get_answer2(content, database_name, question_id, display_settings):
        print("sent: " + str(progress_update))
        response_method('chat_bot_answer_progress', progress_update)
        frontend_log("SENT: " + str(progress_update))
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
        # if os.path.exists(file_path):
        #     os.remove(file_path)
        # if os.path.exists(excel_path):
        #     os.remove(excel_path)
        # if os.path.exists(json_path):
        #     os.remove(json_path)

        # 返回结果
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(combined_json, f, ensure_ascii=False, indent=4)
        print("\nWord Process Results:")
        print(combined_json)
        
        yield {'progress': 100, 'message': [combined_json, [], [[{}, "", os.path.basename(file_path)]]]}
    elif filename.endswith(".pdf"):
        tmpDir = r"./tmp/"
        excel_path = os.path.splitext(file_path)[0] + ".xlsx"
        json_path = os.path.splitext(file_path)[0] + ".json"

        # # 处理成json(todo)
        # table_json = process_pdf_generate_excel(file_path, excel_path, local_path)
        # non_table_json = process_non_table_content(read_pdf(file_path), file_path, local_path)
        # combined_json = table_json + non_table_json


        # pdf转excel
        # if not os.path.exists(excel_path):
        try:
            has_excel, json_content_text = readpdf_scanned(file_path, tmpDir, excel_path)
            print(json_content_text)
        except:
            yield {'progress': 100, 'message': None}
    
        yield {'progress': 50, 'message': "PDF读取完成，正在理解表格..."}
        
        # 读取excel数据
        if has_excel:
            json_content_excel, all_formulas_with_src, all_sheets_info = process_excel(excel_path, local_path, database_name)

            json_str = json.dumps(json_content_excel)
            while "NaN" in json_str:
                json_str = json_str.replace("NaN", "null")
            json_content_excel = json.loads(json_str)
        else:
            json_content_excel = []
            all_formulas_with_src = []
            all_sheets_info = [[{}, "", os.path.basename(file_path)]]
        
        # 文本和excel合并
        json_content = [*json_content_text, *json_content_excel]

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

def response_success(payload={}, print_response=False):
    response = {
        'status': 200,
        'message': "success",
        'payload': payload
    }
    if print_response:
        print(response)
    return response

def response_error(status, message):
    return {
        'status': status,
        'message': message,
        'payload': {}
    }

def response_400(message):
    return response_error(400, message)

def response_404(message):
    return response_error(404, message)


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
        return response_400("No file part")

    file = request.files['file']

    if file.filename == '':
        return response_400("No selected file")
    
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
                return response_400("Reading pdf failed")
    elif file_path.endswith(".xlsx"):
        # 0. 清空数据库
        clear_db()
        clear_graphdb()

        # 1. （不用读取PDF）
        excel_path = file_path
        json_path = os.path.splitext(file_path)[0] + ".json"
    
    else:
        return response_400("Invalid file type. Currently we only support xlsx, xls, docx and pdf")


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
    if 'file' not in request.files:
        return response_400("No file part")

    file = request.files['file']

    if file.filename == '':
        return response_400("No selected file")

    local_path = request.form.get("filepath")
    if not local_path:
        return response_400("No local filepath")
    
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
        return response_success(res)
    else:
        return response_400("Invalid file type. Currently we only support xlsx, xls, docx and pdf")



@app.route("/createEmbedding", methods=['POST'])
def create_embedding_http():
    contents = request.form.get("stringList")
    if not contents:
        return response_400("No content")

    json_contents = json.loads(contents)
    res = create_embedding(json_contents)
    return response_success(res)


@app.route("/queryAgent", methods=['POST'])
def query_agent():
    content = request.form.get("string")
    if not content:
        return response_400("No content")

    # answer = answer_query(content)

    start_time = time.time()
    answer = get_answer2(content)
    print(f"Query time: {time.time() - start_time} s")

    return response_success({"answer": answer}, print_response=True)

# 获取数据库 index
@app.route("/getDatabase", methods=['POST'])
def get_db_index():    
    indexes = get_index_from_milvus()
    return response_success({"indexes": indexes})

# 设置当前数据库 index
@app.route("/setDatabase", methods=['POST'])
def set_db_index():
    index = request.form.get("index")
    if not index:
        return response_400("No index")
    
    # set_milvus_index(index)
    init_db(index)
    DBManager.load(index)
    print("created or loaded database ", index)

    return response_success({"index": index})


# 清空数据库
@app.route("/clearDatabase", methods=['POST'])
def clear_database():
    database_name = request.form.get("database_name")
    if not database_name:
        return response_400("No database_name")

    clear_db(database_name)
    # clear_graphdb()
    DBManager.clear(database_name)
    # DBManager.drop(database_name) # TODO: 区分清空和删除？

    return response_success()

# 获取源文件列表
@app.route("/getFileList", methods=['POST'])
def get_file_list():
    database_name = request.form.get("database_name")
    if not database_name:
        return response_400("No database_name")
    
    try:
        file_list = DBManager.get_all_file_list(database_name)
    except Exception as e:
        print(e)
        return response_400("与数据库的连接断开")
    
    print(file_list)
    return response_success({"list": file_list})

@app.route("/uploadFile", methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return response_400("No file part")

    file = request.files['file']

    if file.filename == '':
        return response_400("No selected file")
    
    # if file.filename.endswith(".xlsx") or file.filename.endswith(".xls"):
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)
    print(file_path + " uploaded!")
    # 只保存文件，不进行别的操作，后续可先处理文件，优化体验
    return response_success()
    # else:
    #     return response_400("Invalid file type. Currently we only support xlsx, xls filling")


@app.route("/fillFile", methods=['POST'])
def fill_table():
    local_filepath = request.form.get("filepath")
    if not local_filepath:
        return response_400("No file path")
    
    filename = os.path.basename(local_filepath.replace("\\", "/"))

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        return response_400("File not exists. might be deleted")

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
        return response_400("Invalid file type. Currently we only support xlsx, xls filling")


@app.route("/downloadFile", methods=['POST'])
def download_file():
    local_filepath = request.form.get("filepath")
    if not local_filepath:
        return response_400("No file path")
    
    filename = os.path.basename(local_filepath.replace("\\", "/"))

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        return response_400("File not exists. might be deleted")

    return send_file(file_path, as_attachment=True, mimetype='application/octet-stream')


def basic_route_handler(required_params, data_op_func, optional_params=[], post_process=None, from_json=False, force_return=False):
    """
    创建一个通用的路由处理器。
    :param required_params: 参数列表，每个元素是参数名称。
    :param data_op_func: 用于操作数据的函数。
    :param optional_params: 可选参数列表。
    :param post_process: 对数据库方法返回的结果进行后处理的可选函数。
    :param from_json: 是否从json中获取参数。
    :param force_return: 是否要求返回结果非空。
    :return: 路由处理函数。
    """
    def route_handler():
        params = {}
        for param_name in required_params + optional_params:
            if request.method == 'GET':
                data_field = request.args
            else:
                data_field = request.json if from_json else request.form
            param_value = data_field.get(param_name)
            
            if not param_value and param_name in required_params:
                return response_400(f"Bad request: {param_name} is required."), 400
            params[param_name] = param_value
        
        result = data_op_func(**params)
        if force_return and not result:
            return response_404("Not found: No data found."), 404
        
        if post_process:
            result = post_process(result)

        return response_success(result) if result is not None else response_success()
    
    return route_handler


# 若不带后缀，默认后缀为xlsx

app.route("/getAllDataByFilename", methods=['GET'], endpoint='get_all_data_by_filename')(
    basic_route_handler(
        ['filename', 'database_name'],
        DBManager.get_all_data_by_filename,
        force_return=True
    )
)

app.route("/getTableDataByFilename", methods=['GET'], endpoint='get_table_data_by_filename')(
    basic_route_handler(
        ['filename', 'database_name'], 
        DBManager.get_table_data_by_filename,
        force_return=True
    )
)

app.route("/getDataById", methods=['GET'], endpoint='get_data_by_id')(
    basic_route_handler(
        ['id', 'database_name'],
        DBManager.get_data_by_id,
        force_return=True
    )
)

app.route("/getDataBySrc", methods=['POST'], endpoint='get_data_by_src')(
    basic_route_handler(
        ['src', 'database_name'],
        DBManager.get_data_by_src,
        from_json=True,
        force_return=True
    )
)

app.route("/getTableQuick", methods=['GET'], endpoint='get_table_quick')(
    basic_route_handler(
        ['filename', 'database_name'],
        lambda filename, database_name:
            DBManager.get_quick_data_by_filename(
                filename if "." in filename else filename + ".xlsx", database_name
        )
    )
)

@app.route("/getSrcFile", methods=['GET'])
def get_src_files_in_db():
    filename = request.args.get('filename')
    if not filename:
        return response_400("Bad request: File name is required.")
    
    if not "." in filename: # 如果没有后缀
        filename += ".xlsx" # 默认后缀为xlsx
    # 直接从files/文件夹中获取文件
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        return response_404("Not found: File not found."), 404
    
    return send_file(file_path, as_attachment=True, mimetype='application/octet-stream')

app.route("/getChatHistory", methods=['GET'], endpoint='get_chat_history')(
    basic_route_handler(
        ['database_name'],
        DBManager.get_chat_history
    )
)

# 清空聊天历史
app.route("/clearChatHistory", methods=['POST'], endpoint='clear_chat_history')(
    basic_route_handler(
        ['database_name'],
        DBManager.clear_chat_history
    )
)

app.route("/addChatRecords", methods=['POST'], endpoint='add_chat_records')(
    basic_route_handler(
        ['database_name', 'records'],
        DBManager.add_chat_records,
        from_json=True
    )
)

app.route("/addBehaviorRecord", methods=['POST'], endpoint='add_behavior_record')(
    basic_route_handler(
        ['database_name', 'record'],
        DBManager.add_behavior_record,
        from_json=True
    )
)

# 
from complete import complete
app.route("/completeText", methods=['POST'], endpoint='complete_text')(
    basic_route_handler(
        ['database_name', 'input'],
        complete,
        optional_params=['include_src'],
        from_json=False
    )
)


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
