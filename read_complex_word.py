from docx import Document
import json
import os
from utils import *
import pandas as pd
from transform_json import *
# 显示完整的数据输出
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.expand_frame_repr', False)
    
def read_word_document(input_path):
    """读取Word文档并提取段落文本和表格数据"""
    doc = Document(input_path)
    document_ordered_content = []
    table_count = 0

    for element in doc.element.body:
        if element.tag.endswith('p'):
            para = [p for p in doc.paragraphs if p._element == element][0]
            if para.text.strip() != "":
                document_ordered_content.append(para.text.strip())
        elif element.tag.endswith('tbl'):
            table = [t for t in doc.tables if t._element == element][0]
            table_content = []
            for row in table.rows:
                row_data = []
                for cell in row.cells:
                    row_data.append(cell.text.strip())
                if any(row_data):
                    table_content.append(row_data)
            if table_content:
                document_ordered_content.append(pd.DataFrame(table_content))
                table_count += 1
    
    return document_ordered_content

def print_non_table_content(document_ordered_content):
    """打印非表格内容的字符串"""
    non_table_contents = ""
    non_table_content = [content for content in document_ordered_content if isinstance(content, str)]
    for content in non_table_content:
        non_table_contents += content + "\n"
    return non_table_contents

def print_table_content(document_ordered_content):
    """打印表格内容的字符串"""
    table_content = [content for content in document_ordered_content if not isinstance(content, str)]
    return table_content

def process_complex_word_document(input_path):
    output_path = os.path.splitext(input_path)[0] + ".xlsx"
    document_ordered_content = read_word_document(input_path)
    # 提取非表格内容
    non_table_contents = print_non_table_content(document_ordered_content)
    # 提取表格内容
    table_contents = print_table_content(document_ordered_content)
    cnt = 0
    result = json.loads("[]")
    for table_content in table_contents:
        cnt = cnt + 1
        print(table_content)
        print("gpt4返回结果")
        table_contents_structured = gpt4_api("对该文段进行实体提取和关系提取，结果以json形式输出（json最外是大括号）。不得省略任何信息，不需写出序号。如果某条数据存在缺失信息（比如某人的住址缺失），该键值对的值用null表示。同一个对象的信息尽量聚合到一起，同一类的对象用数组表示", [construct_user(str(table_content))])
        table_contents_structured = extract_bracket_content(table_contents_structured)
        table_contents_structured = json.loads(table_contents_structured)
        table_contents_structured = json_transform(table_contents_structured, input_path, str(cnt))
        if isinstance(table_contents_structured, list):
            result = result + table_contents_structured
        else: 
            result = result + [table_contents_structured]
    convert_values_int_float(result)  # 把str转成float或者int
    with open(os.path.splitext(input_path)[0] + ".json", 'w', encoding='utf-8') as file:
        json.dump(result, file, ensure_ascii=False, indent=4)
    return result

# if __name__ == "__main__":
#     input_path = "word-demo2\\SRT计划优秀项目奖申请表_行健书院_范娴喆.docx"
#     process_complex_word_document(input_path)