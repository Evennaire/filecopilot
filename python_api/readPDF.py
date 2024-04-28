# importing all the required modules
import pdfplumber
import pandas as pd
from readWord import *
from fill_form import *

def is_inside_bbox(word, bbox):
    # 检查文字是否在给定的边界框内
    x1, top, x2, bottom = bbox
    return x1 <= word['x0'] <= x2 and top <= word['top'] <= bottom

def merge_two_tables(tables): # 合并主表和续表
    headers = [tables[0][1], tables[1][0]] # 主表的headers在第二行
    if len(headers[0]) != len(headers[1]):
        small_table_index = 1 if len(headers[0]) > len(headers[1]) else 0
        big_table_index = 0 if small_table_index == 1 else 1
        to_fill_indices = []
        for i, header in enumerate(headers[big_table_index]):
            if header == None:
                to_fill_indices.append(i)

        for column_index in to_fill_indices:
            for row in tables[small_table_index]:
                row.insert(column_index, None)
    
    new_table = tables[0]
    for row in tables[1][1:]:
        new_table.append(row)
    return new_table



def read_pdf(filepath):
    content_all = []
    last_table_header = None
    last_df = None

    with pdfplumber.open(filepath) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            print("page: " + str(page_number))
            content_with_positions = []

            # 提取表格及位置信息
            table_bboxes = []
            for table in page.find_tables(table_settings=           {"vertical_strategy": "text", 
            "horizontal_strategy": "text",
            "explicit_vertical_lines": [],
            "explicit_horizontal_lines": [],
            "snap_tolerance": 3,
            "snap_x_tolerance": 3,
            "snap_y_tolerance": 3,
            "join_tolerance": 10,
            "join_x_tolerance": 3,
            "join_y_tolerance": 3,
            "edge_min_length": 3,
            "min_words_vertical": 3,
            "min_words_horizontal": 1,
            "intersection_tolerance": 3,
            "intersection_x_tolerance": 3,
            "intersection_y_tolerance": 3,
            "text_tolerance": 3,
            "text_x_tolerance": 3,
            "text_y_tolerance": 3, }):
                # 获取表格的边界框
                bbox = table.bbox
                table_bboxes.append(bbox)
                table_data = table.extract(x_tolerance=3, y_tolerance=3)
               
                content_with_positions.append({
                    "type": "table",
                    "content": table_data,
                    "y0": bbox[1],
                    "y1": bbox[3]
                })

            # 提取文本信息，排除表格内容
            text_blocks = page.extract_words(keep_blank_chars=True, use_text_flow=True)
            if text_blocks:
                merged_paragraph = ""
                last_bottom = 0
                paragraph_gap = 15  # 段落间的垂直距离阈值

                for word in text_blocks:
                    text = word["text"].strip()
                    if text and not any(is_inside_bbox(word, bbox) for bbox in table_bboxes):
                        # 检查是否开始新段落
                        if word["top"] - last_bottom > paragraph_gap and merged_paragraph:
                            content_with_positions.append({
                                "type": "text",
                                "content": merged_paragraph,
                                "y0": text_blocks[0]["top"],
                                "y1": last_bottom
                            })
                            merged_paragraph = ""

                        merged_paragraph += text + " "
                        last_bottom = word['bottom']

                # 添加最后一个段落
                if merged_paragraph:
                    content_with_positions.append({
                        "type": "text",
                        "content": merged_paragraph,
                        "y0": text_blocks[0]["top"],
                        "y1": last_bottom
                    })
            
            
            # 按照位置（y0 坐标）排序所有内容
            sorted_content = sorted(content_with_positions, key=lambda x: x['y0'])

            # 输出排序后的内容
            table_explain = ""
            last_type = None
            for content in sorted_content:
                # print(content['content'])
                if content['type'] == 'text':
                    # 文本
                    content_all.append(content['content'])
                    table_explain = content['content']
                    last_type = "text"

                elif content['type'] == 'table':
                    # 表格
                    table = content['content']
                    current_header = table[0]
                    if last_type != "text" and last_table_header != None and [item for item in last_table_header if item] == [item for item in current_header if item]:
                        # 跨页表格，合并数据
                        last_df = merge_two_tables([last_df, table])
                    else:
                        # 保存上一个表格
                        if last_df is not None:
                            content_all.append(pd.DataFrame(last_df))

                        # 开始新表格
                        if last_type == None:
                            table_explain = "续表"
                        table.insert(0, [table_explain])
                        table_explain = ""

                        last_df = table[0:] #, columns=current_header
                        last_table_header = current_header
                    
                    last_type = "table"


        # 保存最后一个表格
        if last_df is not None:
            content_all.append(pd.DataFrame(last_df))

    return content_all

# 提取pdf中的表格
def process_pdf_generate_excel(input_path, output_path, local_path):
    pdf_ordered_content = read_pdf(input_path)
    for content in pdf_ordered_content:
        print(content)
    write_tables_to_excel(pdf_ordered_content, output_path)
    all_sheets_data = {}
    all_formulas_with_src = []
    all_sheets_info = []
    try:
        all_sheets_data, all_formulas_with_src, all_sheets_info = process_excel(output_path, local_path) #process_all_sheets(output_path)
    except Exception as e:
        print(f"Error processing file:'{input_path}': {e}", file=sys.stderr)
        
    return all_sheets_data, all_formulas_with_src, all_sheets_info



if __name__ == "__main__":
    # input_path = "./files/成都市市政工程建筑信息模型（BIM）施工技术规定（试用版）.pdf"
    input_path = "./files/GY.pdf"
    excel_path = input_path.replace(".pdf", ".xlsx")
    json_path = input_path.replace(".pdf", ".json")

    # 处理成json(todo)
    table_json = process_pdf_generate_excel(input_path, excel_path, "local_path")
    non_table_json = process_non_table_content(read_pdf(input_path), input_path, "local_path")
    combined_json = table_json + non_table_json

    # 返回结果
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(combined_json, f, ensure_ascii=False, indent=4)