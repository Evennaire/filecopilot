from flask import Flask, request
import os
import json
from database import store_to_db, load_from_db, clear_db
from embedding import process_embedding
from readExcel import process_all_sheets
from json_to_triple import convert_json_file_to_triples
from graph_database import create_graph
from readWord import *

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = '.'
app.config['DEBUG'] = True

# CORS(app, resources={r"/*": {"origins": "*"}})

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"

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
        if process_res:
            triple_name, triple_path = process_res[0]["file"]["name"], process_res[0]["file"]["path"]

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(process_res, f, ensure_ascii=False)
        triple_res = convert_json_file_to_triples(json_path)
        triple_embeddings = process_embedding(triple_res, 0)
        triple_cnt = store_to_db(triple_embeddings, 0, triple_name, triple_path)

        print("\nExcel Process Results:")
        print(process_res)
        print("\nExcel Triples:")
        print(triple_res)
        print("\nProcessed Triple Count: ", triple_cnt)

        if os.path.exists(file_path):
            os.remove(file_path)
        if os.path.exists(json_path):
            os.remove(json_path)

        response['payload'] = process_res

        return response
    elif file.filename.endswith(".docx"):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        json_path = os.path.splitext(file_path)[0] + ".json"

        file.save(file_path)
        assert len(file.filename.split(".")) == 2
        excel_filename = file.filename.split(".")[0] + ".xlsx"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], excel_filename)

        process_res = process_word_generate_excel(file_path, output_path)
        if process_res:
            triple_name, triple_path = process_res[0]["file"]["name"], process_res[0]["file"]["path"]

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(process_res, f, ensure_ascii=False)
        triple_res = convert_json_file_to_triples(json_path)
        triple_embeddings = process_embedding(triple_res, 0)
        triple_cnt = store_to_db(triple_embeddings, 0, triple_name, triple_path)

        print("\nWord Process Results:")
        print(process_res)
        print("\nWord Triples:")
        print(triple_res)
        print("\nProcessed Triple Count: ", triple_cnt)

        process_non_table_content = get_non_table_content(file_path)
        process_json_table_content = get_table_content_to_json(file_path)
        if os.path.exists(file_path):
            os.remove(file_path)
        if os.path.exists(output_path):
            os.remove(output_path)
        if os.path.exists(json_path):
            os.remove(json_path)

        # todo
        if process_json_table_content == None:
            response['payload'] = process_res
        else:
            response['payload'] = {"word": [process_json_table_content]}
        return response
    else:
        response['status'] = 400
        response['message'] = "Invalid file type. Currently we only support xlsx, xls, docx"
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
    file_name, file_path = json_contents[0]["file"]["name"], json_contents[0]["file"]["path"]

    create_graph(json_contents)

    embeddings = process_embedding(json_contents, 1)
    embedding_cnt = store_to_db(embeddings, 1, file_name, file_path)
    print("Processed Embedding Count: ", embedding_cnt)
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

    embedding = process_embedding(content, 2)
    answer = load_from_db(content, embedding)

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
