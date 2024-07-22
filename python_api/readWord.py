from docx import Document
import json
import os
from utils import *
from readExcel import *
import pandas as pd
# 显示完整的数据输出
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.expand_frame_repr', False)

def merge_and_split_text(paragraphs_with_pos, max_length):
    """将短文本段落合并并切分为长度不超过max_length的块"""
    chunks_with_pos = []
    current_chunk = ""
    current_pos = None

    def split_long_text(text, pos):
        """辅助函数：切分过长的文本"""
        words = text.split()
        sub_chunk = ""
        sub_chunks = []
        for word in words:
            if len(sub_chunk) + len(word) + 1 > max_length:
                sub_chunks.append((sub_chunk, pos))
                sub_chunk = word
            else:
                sub_chunk += (" " + word if sub_chunk else word)
        if sub_chunk:
            sub_chunks.append((sub_chunk, pos))
        return sub_chunks

    for para, pos in paragraphs_with_pos:
        if len(current_chunk) + len(para) + 1 > max_length:
            chunks_with_pos.extend(split_long_text(current_chunk, current_pos))
            current_chunk = para
            current_pos = pos
        else:
            current_chunk += (" " + para if current_chunk else para)
            current_pos = pos
    
    if len(current_chunk) > max_length:
        chunks_with_pos.extend(split_long_text(current_chunk, current_pos))
    else:
        chunks_with_pos.append((current_chunk, current_pos))

    return chunks_with_pos

# def read_word_document(input_path):
#     """读取Word文档并提取段落文本和表格数据"""
#     doc = Document(input_path)
#     document_ordered_content = []
#     table_count = 0
#     document_ordered_content_pos = []

#     for element in doc.element.body:
#         if element.tag.endswith('p'):
#             para_index = [(i,p) for i, p in enumerate(doc.paragraphs) if p._element == element][0]
#             index = para_index[0]
#             para = para_index[1]
#             if para.text.strip() != "":
#                 document_ordered_content.append(para.text.strip())
#                 document_ordered_content_pos.append(("para", index))
#         elif element.tag.endswith('tbl'):
#             table_index = [(i,t) for i,t in enumerate(doc.tables) if t._element == element][0]
#             index = table_index[0]
#             table = table_index[1]
#             table_content = []
#             for row in table.rows:
#                 row_data = []
#                 for cell in row.cells:
#                     row_data.append(cell.text.strip())
#                 if any(row_data):
#                     table_content.append(row_data)
#                 print(row_data)
#             if table_content:
#                 document_ordered_content.append(pd.DataFrame(table_content))
#                 document_ordered_content_pos.append(("table", index))
#                 table_count += 1
    
#     return document_ordered_content, document_ordered_content_pos

def table_to_text(table):
    """将表格转换成一个完整的字符串"""
    table_content = []
    for row in table.rows:
        row_data = [cell.text.strip() for cell in row.cells if cell.text.strip() != ""]
        if row_data:
            table_content.append(' | '.join(row_data))
    return ' || '.join(table_content)  # 用双竖线分隔表格的每一行内容

def read_word_document(input_path, max_length=500):
    """读取Word文档并提取段落文本和表格数据，并将短文本合并且长文本切分为较短部分"""
    doc = Document(input_path)
    document_ordered_content = []
    document_ordered_content_pos = []

    temp_paragraphs_with_pos = []

    for element in doc.element.body:
        if element.tag.endswith('p'):
            para_index = [(i, p) for i, p in enumerate(doc.paragraphs) if p._element == element][0]
            index = para_index[0]
            para = para_index[1]
            if para.text.strip() != "":
                temp_paragraphs_with_pos.append((para.text.strip(), index))
        elif element.tag.endswith('tbl'):
            table_index = [(i, t) for i, t in enumerate(doc.tables) if t._element == element][0]
            index = table_index[0]
            table = table_index[1]
            table_text = table_to_text(table)
            temp_paragraphs_with_pos.append((table_text, index))
    
    if temp_paragraphs_with_pos:
        chunks_with_pos = merge_and_split_text(temp_paragraphs_with_pos, max_length)
        for chunk, pos in chunks_with_pos:
            document_ordered_content.append(chunk)
            document_ordered_content_pos.append(("para", pos))
    
    return document_ordered_content, document_ordered_content_pos

def print_non_table_content(document_ordered_content):
    """打印非表格内容的字符串"""
    non_table_contents = ""
    non_table_content = [content for content in document_ordered_content if isinstance(content, str)]
    for content in non_table_content:
        non_table_contents += content + "\n"
    return non_table_contents

def print_table_content(document_ordered_content):
    """打印表格内容的字符串"""
    table_contents = ""
    table_content = [content for content in document_ordered_content if not isinstance(content, str)]
    for content in table_content:
        table_contents += content + "\n"
    return table_contents

def write_tables_to_excel(document_ordered_content, output_path):
    """将提取的表格数据写入Excel文件"""
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for index, content in enumerate(document_ordered_content):
            if isinstance(content, pd.DataFrame) and not content.empty:
                content.to_excel(writer, sheet_name=f"Table{index+1}", index=False, header=False)

def process_word_generate_excel(input_path, output_path):
    document_ordered_content, document_ordered_content_pos = read_word_document(input_path)
    table_cnt = 0
    for index, content in enumerate(document_ordered_content):
        if isinstance(content, pd.DataFrame) and not content.empty:
            table_cnt += 1
    if table_cnt > 0:
        write_tables_to_excel(document_ordered_content, output_path)
        try:
            all_sheets_data = process_all_sheets(output_path)
        except Exception as e:
            print(f"Error processing file:'{input_path}': {e}", file=sys.stderr)
            all_sheets_data = []
    else:
        all_sheets_data = []
    return all_sheets_data

def get_non_table_content(input_path):
    document_ordered_content, document_ordered_content_pos = read_word_document(input_path)
    non_table_content = print_non_table_content(document_ordered_content)
    return non_table_content

def get_table_content_to_json(input_path):
    document_ordered_content, document_ordered_content_pos = read_word_document(input_path)
    table_content = print_table_content(document_ordered_content)
    table_content_structured = gpt4_api("把这段文字转成结构化的 JSON 数据（key: value的格式，例如“姓名:xx”），只需要输出转换后的 JSON，不要遗漏任何数据", [construct_user(str(table_content))])
    try:
        table_content_structured = json.loads(table_content_structured)
        return table_content_structured
    except:
        return None

def process_non_table_content(document_ordered_content, file_path, local_path):
    non_table_content = [content for content in document_ordered_content if isinstance(content, str)]
    transformed_json = transform_non_table_info(non_table_content, file_path, "", local_path)
    return transformed_json


def fill_word_document(input_path, output_path, document_ordered_content, document_ordered_content_pos):
    """读取Word文档并提取段落文本和表格数据"""
    doc = Document(input_path)

    for content, pos in zip(document_ordered_content, document_ordered_content_pos):
        if pos[0] == "para":
            doc.paragraphs[pos[1]].text = content
        elif pos[0] == "table":
            table = doc.tables[pos[1]]
            # 把pd数据填回表格
            for row_index, row in content.iterrows():
                for col_index, value in enumerate(row):
                    # 确保行索引和列索引在Word表格的范围内
                    if row_index < len(table.rows) and col_index < len(table.columns):
                        cell = table.rows[row_index].cells[col_index]
                        cell.text = str(value)

    doc.save(output_path)


if __name__ == "__main__":
    # input_path = "./files/成都市市政工程建筑信息模型（BIM）施工技术规定（试用版）.pdf"
    # input_path = "./files/test.docx"
    pass

    # # 处理成json(todo)
    # table_json = process_word_generate_excel(input_path, excel_path)
    # non_table_json = process_non_table_content(input_path, input_path)
    # combined_json = table_json + non_table_json

    # # 返回结果
    # with open(json_path, 'w', encoding='utf-8') as f:
    #     json.dump(combined_json, f, ensure_ascii=False, indent=4)