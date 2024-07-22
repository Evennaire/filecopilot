# fitz, pymupdf
import os
import fitz
from ocr import ocr_api
from utils import *
import pandas as pd
from io import StringIO
from openpyxl import load_workbook
from inference import table_inference
from PIL import Image, ImageDraw
import numpy as np
from uuid import uuid4
from transform_json import transform_non_table_info


def ave(l):
    if len(l) == 0:
        return 0
    return sum(l)/len(l)

def mymin(l):
    if len(l) == 0:
        return 0
    return min(l)

def mymax(l, maxnum=1000):
    if len(l) == 0:
        return maxnum
    return max(l)

def get_table_areas(df):
    prompt = """
你是一个专业的表格读取员，拥有对表格内容的强大的语义理解能力。输入一个excel总表，表格中许多项可能为空，表示数据缺失，用null表示。总表可能包含多个分表区域，即可能会分成多个主要部分，分表区域必须包括表头和数据行，不包括表格标题。
请输出这些表格区域的开始行和结束行，以json列表的格式输出，示例格式如下：[subtable1_start_row, subtable1_end_row, subtable2_start_row, subtable2_end_row]，不要输出多余内容。请考虑语义后正确拆分表格。注意：一定要把表头包含进去，表头可能有多行。
如果你认为输入的内容不包含表格，请返回空列表。
    """
    user_example = """
|    | 1                                            | 2               | 3                | 4          | 5           |
|---:|:---------------------------------------------|:----------------|:-----------------|:-----------|:------------|
|  0 | nan                                          | 北京控股LIMITED | nan              | nan        | nan         |
|  1 | 综合现金流量表                               | 有限公司        | nan              | nan        | nan         |
|  2 | 截至二零二二年十二月三十一日止年度           | nan             | nan              | nan        | nan         |
|  3 | nan                                          | BEIJING*        | nan              | nan        | nan         |
|  4 | nan                                          | nan             | 二零二二年       | nan        | 二零二一年  |
|  5 | nan                                          | nan             | 千港元           | nan        | 干港元      |
|  6 | 经营业务之现金流量（续）                     | nan             | nan              | nan        | nan         |
|  7 | 存货增加                                     | nan             | (34,986)         | nan        | (997,449)   |
|  8 | 服务特许权安排下之应收款项增加               | nan             | (258,479)        | nan        | (329,910)   |
| 9 | 大修理及不利合同拨备减少                     | nan             | (96,873)         | nan        | (11,767)    |
| 10 | 界定福利负债增加                             | nan             | nan          | nan        | nan     |
| 11 | 已缴中国大陆所得税                           | nan             | (1,015,759)      | nan        | (862,553)   |
| 12 | 已缴海外所得税                               | nan             | (401,686)        | nan        | (78,538)    |
| 13 | 经营业务所得之现金流量净额                   | nan             | 6,172,072        | nan        | 8,253,064   |
| 14 | nan                                          | nan             | 北京控股有限公司 | nan        | 63          |
| 15 | nan                                          | nan             | nan              | 2022年年报 | nan         |
"""
    assistant_example = """
```json
[4, 22]
```
"""
    print(prompt)
    print(df.to_markdown())

    res = gpt4_api(prompt, [construct_user(user_example), construct_assistant(assistant_example), construct_user(df.to_markdown())], temperature=0)
    if res == None:
        res = ""
    pattern = r'\[.*\]'
    match = re.search(pattern, res, re.S)
    if match:
        json_str = match.group()
        try:
            table_rows = json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败：{e}")
            print("解析失败的返回结果：" + res)
            table_rows = []
    else:
        print(f'未找到匹配json, 返回：{res}')
        table_rows = []
    
    print(table_rows)
    return table_rows

def array_to_df(rows, cols):
    # 1. 统计列信息
    item_to_col_index = {}
    for i, col in enumerate(cols):
        for item in cols[i]:
            item_to_col_index[str(item)] = i

    # 2. 放到二维行列上
    col_num = len(cols)
    table = []
    for row in rows:
        table_row = [("",0,0,0,0)]*col_num
        for item in row:
            col_index = item_to_col_index[str(item)]
            new_item = (table_row[col_index][0] + item[0], item[1], item[2], item[3], item[4])
            table_row[col_index] = new_item
        table.append(table_row)

    # Convert to Markdown
    markdown_table = ""

    for row in table:
        markdown_row = "| "
        for item in row:
            text = item[0]
            markdown_row += text + " | "
        markdown_table += markdown_row + "\n"

    # 使用pandas读取Markdown格式的字符串
    df = pd.read_table(
        StringIO(markdown_table.replace(' ', '')), 
        sep="|",
        # index_col=0,
        on_bad_lines='skip',
        header=None,
        # keep_default_na=False
    ).dropna(
        axis=1,
        how='all'
    )
    #.iloc[1:]
    print(df)

    return df



def fix_markdown_table(md_table, sep=','):
    # 将输入的Markdown表格字符串分割成行
    lines = md_table.strip().split('\n')
    
    # 确定最大列数
    max_columns = 0
    for line in lines:
        column_count = line.count(sep)
        if column_count > max_columns:
            max_columns = column_count
    
    # 修正每一行，确保列数相同
    fixed_lines = []
    for line in lines:
        current_count = line.count(sep)
        # 如果当前行的列数少于最大列数，添加缺失的列
        if current_count < max_columns:
            line += sep * (max_columns - current_count)
        fixed_lines.append(line)
    
    # 将修正后的行合并回一个字符串
    fixed_md_table = '\n'.join(fixed_lines)
    return fixed_md_table

def readpdf_scanned(pdfPath, imgDir, output_path, zoom_x=3, zoom_y=3, rotation_angle=0):
    if not os.path.exists(imgDir):
        os.mkdir(imgDir)
    # 打开PDF文件
    pdf = fitz.open(pdfPath)
    # 逐页读取PDF
    imgs = []
    for pg in range(0, pdf.page_count):
        page = pdf[pg]
        # 设置缩放和旋转系数
        trans = fitz.Matrix(zoom_x, zoom_y).prerotate(rotation_angle)
        pm = page.get_pixmap(matrix=trans, alpha=False)
        # 开始写图像
        imgPath = imgDir + str(pg) + ".png"
        pm.save(imgPath)
        imgs.append(imgPath)
    pdf.close()

    # imgs = [imgs[3]]
    ocrs = [None] * len(imgs)
    data_list = imgs
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:#len(data_list)
        # Create a future for each POST request
        futures_to_indices = {executor.submit(ocr_api, data):i for i, data in enumerate(data_list)}
        # Wait for all futures to complete and get their results
        for future in concurrent.futures.as_completed(futures_to_indices):
            index = futures_to_indices[future]
            try:
                ocr_res, ocr_res_full = future.result()
                print(f"response of future {index}")  # Or process the response data as needed
                # print(ocr_res)
                # print(ocr_res_full)
                ocrs[index] = ocr_res
            except Exception as e:
                print(f"Request failed: {e}")
                ocrs[index] = None
                # raise Exception()

    # for index, data in enumerate(data_list):
    #     ocr_res, ocr_res_full = ocr_api(data)
    #     print(f"response of future {index}")  # Or process the response data as needed
    #     print(ocr_res)
    #     print(ocr_res_full)
    #     ocrs[index] = ocr_res_full
            

    # for i, imgPath in enumerate(imgs):
    #     print(f"page {i+1} / {len(imgs)}")
    #     ocr_res, ocr_res_full = ocr_api(imgPath)
    #     if ocr_res == None:
    #         raise Exception
    #     ocrs.append(ocr_res_full)

    # ocr_res --gpt--> excel表格 --> json 入库
#     data_list = []
#     prompt = """
# 输入一个pdf的OCR识别结果，请帮忙根据语义整理成表格形式。注意：
# 1. 表格包括标题和表格主体。主体包括表头和数据行。标题位于第一行，主要说明表格的用途、属性等，需要补齐剩余列使得与下面的表头的列数一致。表头需要包含重要的有区分的语义信息，如不同年份、不同时期等，与下面的数据行对应对齐。
# 2. 单位如港元、人民币等一般不会单独作为一个单元格，需要和项目名合并，或增加一列标明该行的单位；附注也应该是单独一列
# 2. 不应出现值完全为空的表列。
# 3. 必须保证每行的列数相等。
# 请适当整理并修正错别字、换行导致识别分开等错误，然后以markdown格式输出表格，分隔符为|
#     """
#     for ocr_res in ocrs:
#         data_list.append((prompt, [construct_user(ocr_res)]))
    
    # table_inference_reses = table_inference("", imgs, [])
    table_inference_reses = [None] * len(ocrs)


    dfs_all = []
    paragraphs_all = []
    for ocr_res,imgPath, table_inference_res in zip(ocrs,imgs, table_inference_reses):
        # df, paragraphs = ocr_to_markdown(ocr_res, col_align_tolerance=80, row_align_tolerance=13)
        # dfs_all.append(df)
        paragraphs = [' '.join([word[0] for word in ocr_res])]
        paragraphs_all.extend(paragraphs)
        
        # df = ocr_to_df(ocr_res)

        # # ocr to tokens
        # tokens = []
        # for word in ocr_res:
        #     tokens.append({'bbox':[word[1], word[2], word[5], word[6]], 'text': word[0]})
        # table_extraction_res, crop_bboxes, csvs, rotateds = table_inference_res
        # dfs = ocr_and_extracted_table_to_df(ocr_res, table_extraction_res, crop_bboxes, rotateds, imgPath)
        # print(table_extraction_res)
        # dfs = csv2df(csvs)
        # dfs_all.extend(dfs)
        
        
    # gpt解析全部表格
    # 并行调用gpt
    # gpts_res = gpt4s_bulk(data_list)
    # for start_index in range(0, len(data_list), 4):
    #     end_index = min(len(data_list), start_index+4)
    #     gpts_res.extend(gpt4s_bulk(data_list[start_index:end_index]))
    # 3min 和4min25左右报超时错误
    # dfs = []
    # for gpt_res in gpts_res:

    #     # # gpt_res = turbo_api(prompt, [construct_user(ocr_res)], temperature=0, top_p=0.45)
    #     # gpt_res = gpt4_api(prompt, [construct_user(ocr_res)], model='gpt-4-turbo-preview', temperature=0, top_p=0.2)
    #     # # , response_format={ "type": "json_object" })
    #     print(gpt_res)


    #     # 从Markdown内容中移除```字符
    #     markdown_content = gpt_res.strip('```').strip('markdown')
    #     markdown_content = fix_markdown_table(markdown_content, sep='|')
    #     markdown_content = '\n'.join([line for line in markdown_content.split('\n') if not '---' in line])

    #     print(markdown_content)

    #     # 使用pandas读取Markdown格式的字符串
    #     # 
    #     df = pd.read_table(
    #         StringIO(markdown_content.replace(' ', '')), 
    #         sep="|",
    #         # index_col=0,
    #         on_bad_lines='skip',
    #         header=None,
    #         # keep_default_na=False
    #     ).dropna(
    #         axis=1,
    #         how='all'
    #     )
    #     #.iloc[1:]
    #     print(df)
        
    #     # 处理DataFrame：移除空白列和行，重置index
    #     # df = df.dropna(axis=1, how='all') # 移除全是NaN的列
    #     # df = df.dropna(axis=0, how='all') # 移除全是NaN的行
    #     # df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x) # 去除每个单元格两侧的空格
    #     # df.reset_index(drop=True, inplace=True)
    #     # print("----")
    #     # print(df)
    #     # print("----")

    #     dfs.append(df)

    
    # 保存DataFrame到Excel文件
    if dfs_all:
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            for i, df in enumerate(dfs_all):
                if df is not None and isinstance(df, pd.DataFrame):
                    print(f"writing df {i+1} / {len(dfs_all)}...")
                    df.to_excel(writer, header=False, index=False, sheet_name=f'Sheet{i}')
                else:
                    print(f"no df {i+1} / {len(dfs_all)}...")
    
    # # 保存文本到TXT文件
    # with open("test.txt", 'w', encoding='utf-8') as f:
    #     f.writelines([para+"\n" for para in paragraphs_all])
    return False, transform_non_table_info(paragraphs_all, os.path.basename(pdfPath), "", os.path.basename(pdfPath))

def ocr_to_markdown(ocr_results, col_align_tolerance=80, row_align_tolerance=10):
    # print(ocr_results)
    # Preprocess: Sort by pos_top to prepare for row grouping
    sorted_by_top = sorted(ocr_results, key=lambda x: x[3])
    
    # 1. Group texts by rows considering align_tolerance
    rows = []
    current_row = [sorted_by_top[0]]
    for text, left, right, top, bottom in sorted_by_top[1:]:
        if abs(bottom - current_row[-1][4]) <= row_align_tolerance:
            current_row.append((text, left, right, top, bottom))
        else:
            rows.append(current_row)
            current_row = [(text, left, right, top, bottom)]
    rows.append(current_row)  # Add the last row
    print(rows)
    item_to_row_index = {}
    # Sort each row's elements by pos_left to prepare for column grouping
    for i, row in enumerate(rows):
        rows[i] = sorted(row, key=lambda x: x[1])
        for item in rows[i]:
            item_to_row_index[str(item)] = i

    for row in rows:
        print(row)
    
    # 2. Determine columns by checking alignment of left and right and center positions within each row
    # 因为单元格可能是左对齐、右对齐和居中对齐
    # 找出所有可能对齐的列，然后优先对齐数量多(或对齐方式相同?)的列
    cols = []
    for row in rows:
        for item in sorted(row, key=lambda x: x[1]):  # Sort row items by left position
            possible_aligned_col_indices = []
            # placed = False
            
            for col_index, col in enumerate(cols):
                # print("checking item " + str(item) + " in col " + str(col[0]))
                # print(col)
                # print(abs(item[1] - ave([col_item[1] for col_item in col])))
                # print(abs(item[2] - ave([col_item[2] for col_item in col])))
                # print(abs((item[1]+item[2])/2 - ave([(col_item[1]+col_item[2])/2 for col_item in col])))
                if abs(item[1] - ave([col_item[1] for col_item in col])) <= col_align_tolerance \
                    or abs(item[2] - ave([col_item[2] for col_item in col])) <= col_align_tolerance \
                    or abs((item[1]+item[2])/2 - ave([(col_item[1]+col_item[2])/2 for col_item in col])) <= col_align_tolerance \
                :
                    possible_aligned_col_indices.append(col_index)
                    # col.append(item)
                    # placed = True
                    # break
            
            # print(possible_aligned_col_indices)
            if len(possible_aligned_col_indices) > 0:
                longest_col_index = possible_aligned_col_indices[0]
                for i in possible_aligned_col_indices[1:]:
                    
                    if len(list(set([item_to_row_index[str(item)] for item in cols[i]]))) > len(list(set([item_to_row_index[str(item)] for item in cols[longest_col_index]]))):
                        longest_col_index = i

                cols[longest_col_index].append(item)
            else:
                cols.append([item])
    
    cols = sorted(cols, key=lambda x: x[0][1]) # left排序
    
    print()
    print('columns before moving:')
    for col in cols:
        print(col)

    # 3. 识别表格区域
    df = array_to_df(rows, cols)
    table_areas = get_table_areas(df)

    # 3.5 把非表格区域（目前暂时是所有区域）的文字保存为txt，后续可以以文本形式加入数据库
    paragraphs = []
    # for i in range(0, len(table_areas)+1, 2):
    #     if i == 0:
    #         text_start = 0
    #         text_end = table_areas[i] - 1 if len(table_areas) > 0 else len(rows)-1
    #     elif i == len(table_areas):
    #         text_start = table_areas[i-1] + 1
    #         text_end = len(rows) - 1
    #     else:
    #         text_start = table_areas[i-1] + 1
    #         text_end = table_areas[i]-1

    #     if text_end >= text_start and text_end < len(rows) and text_start >= 0:
    #         # [text_start : text_end+1]
    #         paragraph = ""
    #         for row in rows[text_start:text_end+1]:
    #             for cell in row:
    #                 paragraph += cell[0] + " "
    #         paragraphs.append(paragraph)
    paragraph = ""
    for row in rows:
        for cell in row:
            paragraph += cell[0] + " "
    paragraphs.append(paragraph)
    if len(table_areas) == 0:
        return None, paragraphs
    
    # 4. 分区域删除空余的columns，使得表格紧密排列
    for i in range(1, len(table_areas), 2):
        table_areas[i] = table_areas[i] + 1
    if len(table_areas) > 0:
        if table_areas[0] > 0:
            table_areas.insert(0, 0)
        if table_areas[-1] < len(rows):
            table_areas.append(len(rows))

    for i in range(len(table_areas)-1):
        start_row = table_areas[i]
        end_row = table_areas[i+1]
        print(f"cleaning area: {start_row}:{end_row} ...")
        for col_index, col in enumerate(cols):
            if col_index==0:
                continue

            for move_toward_col_index in range(col_index-1, -1, -1):
                movable = True
                for item in col:
                    row_index = item_to_row_index[str(item)]
                    if row_index in range(start_row, end_row):
                        if row_index in [item_to_row_index[str(toward_item)] for toward_item in cols[move_toward_col_index]]:
                            movable = False
                
                if not movable:
                    move_toward_col_index += 1
                    break
            
            if move_toward_col_index < col_index and move_toward_col_index > -1:
                print(f"moving {col_index} (row area: {start_row} to {end_row-1}) toward {move_toward_col_index}:")
                to_remove_items = []
                for item in col:
                    row_index = item_to_row_index[str(item)]
                    if row_index in range(start_row, end_row):
                        to_remove_items.append(item)

                cols[move_toward_col_index].extend(to_remove_items)
                cols[col_index] = [item for item in col if item not in to_remove_items]

    cols = [sublist for sublist in cols if len(sublist) > 0]


    print()
    print('columns after moving:')
    for col in cols:
        print(col)

    # 5. Normalize rows to have the same number of columns and fill missing cells with empty strings
    df = array_to_df(rows, cols)

    return df, paragraphs


def ocr_and_extracted_table_to_df(ocr_res, table_extraction_res, crop_bboxes, rotateds, img_path):
    if len(table_extraction_res) == 0:
        return []
    # 根据ocr结果和表格识别结果整理表格为dataframe形式
    # ocr_res: [['指标', 155, 211, 245, 211, 245, 257, 155, 257], ['2020', 726, 217, 810, 217, 810, 255, 726, 255], ['2021', 916, 219, 1000, 216, 1002, 256, 917, 259], ['2022', 1105, 215, 1190, 215, 1190, 257, 1105, 257]]
    # table_extraction_res: [[{'bbox': [18.378135681152344, 52.9671745300293, 490.7121887207031, 90.58064270019531], 'column_nums': [0], 'row_nums': [0], 'column header': False, 'subcell': False, 'projected row header': False, 'cell text': '', 'spans': []}, {'bbox': [18.378135681152344, 90.8576889038086, 490.7121887207031, 132.36817932128906], 'column_nums': [0], 'row_nums': [1], 'column header': False, 'subcell': False, 'projected row header': False, 'cell text': '', 'spans': []}]]
    # print(ocr_res)
    # 把表格识别bbox修正为全局bbox
    ocr_res = sorted(ocr_res, key=lambda x: x[1])
    # print(ocr_res)
    rotated_all = False
    for table_res, crop_bbox, rotated in zip(table_extraction_res, crop_bboxes, rotateds):
        """
        bbox = [cropped_img.size[0]-bbox[3]-1,
                        bbox[0],
                        cropped_img.size[0]-bbox[1]-1,
                        bbox[2]]
        """

        for cell in table_res:
            if rotated != 0:
                rotated_all = True
                width = crop_bbox[3] - crop_bbox[1]
                cell['bbox'] = [cell['bbox'][1], width-cell['bbox'][2]-1, cell['bbox'][3], width-cell['bbox'][0]-1]
                # print(cell['bbox'])
            cell['bbox'][0] += crop_bbox[0]
            cell['bbox'][1] += crop_bbox[1]
            cell['bbox'][2] += crop_bbox[0]
            cell['bbox'][3] += crop_bbox[1]
            # print(cell['bbox'])
        

    # 打开图片
    img = Image.open(img_path)
    draw = ImageDraw.Draw(img)
    
    # 绘制OCR结果的边界框，使用红色
    for item in ocr_res:
        label, x1, y1, x2, y2, x3, y3, x4, y4 = item
        draw.polygon([x1, y1, x2, y2, x3, y3, x4, y4], outline='red')
    
    # 绘制表格识别结果的边界框，使用蓝色
    for table in table_extraction_res:
        for cell in table:
            bbox = cell['bbox']
            draw.rectangle(bbox, outline='blue')
    
    # 保存修改后的图片
    new_img_path = img_path.replace('.png', '_marked.png')
    img.save(new_img_path)
    print(f"Image saved as {new_img_path}")

    ocr_res_placed = [False] * len(ocr_res)
    df = pd.DataFrame()
    df_tbex = pd.DataFrame()

    # 遍历表格识别结果中的每个单元格
    for tbex_cell_id, cell in enumerate(table_extraction_res[0]):  # 假设只有一个表格，且在第一个元素中
        bbox = cell['bbox']
        cell_text = ''
        ocr_cell_id = -1
        # # 计算中心点，用于与OCR结果匹配
        # center_x = (bbox[0] + bbox[2]) / 2
        # center_y = (bbox[1] + bbox[3]) / 2

        # 遍历OCR结果，找到中心点在单元格内的文本
        for i, text_res in enumerate(ocr_res):
            text, x1, y1, x2, y2, x3, y3, x4, y4 = text_res
            center_x = (x1+x3)/2
            center_y = (y1+y3)/2
            # 简单的检查：如果OCR文本的中心在单元格的bbox内，则假设该文本属于该单元格
            if bbox[0] <= center_x <= bbox[2] and bbox[1] <= center_y <= bbox[3]:
                cell_text = text
                ocr_res_placed[i] = True
                ocr_cell_id = i
                break
        
        # 确定单元格位置并填充数据
        # 注意：这里假设每个单元格的`row_nums`和`column_nums`都只有一个元素
        row_num = cell['row_nums'][0]
        col_num = cell['column_nums'][0]
        
        # 如果DataFrame还没有足够的行，添加行
        while len(df) <= row_num:
            df = pd.concat([df, pd.DataFrame([[np.nan] * len(df.columns)])], ignore_index=True)
            df_tbex = pd.concat([df_tbex, pd.DataFrame([[-1] * len(df_tbex.columns)])], ignore_index=True)
        
        # 如果DataFrame还没有足够的列，添加列
        while len(df.columns) <= col_num:
            df[len(df.columns)] = [np.nan] * len(df)
            df_tbex[len(df_tbex.columns)] = [-1] * len(df_tbex)
        
        # 填充单元格
        if isinstance(df.iloc[row_num, col_num], str):
            df.iloc[row_num, col_num] = df.iloc[row_num, col_num] + cell_text
        else:
            df.iloc[row_num, col_num] = cell_text
        df_tbex.iloc[row_num, col_num] = tbex_cell_id
    
    if rotated_all:
        df = df.T
        df = df.iloc[::-1]
        df.reset_index(drop=True, inplace=True)
        
        df_tbex = df_tbex.T
        df_tbex = df_tbex.iloc[::-1]
        df_tbex.reset_index(drop=True, inplace=True)

    # print("修改前")
    # print(df)
    ave_lefts = []
    ave_rights = []
    ave_tops = []
    ave_bottoms = []
    for col in range(len(df_tbex.columns)):
        ave_left = mymin([table_extraction_res[0][x]['bbox'][0] for x in df_tbex.iloc[:, col] if x >= 0])
        ave_right = mymax([table_extraction_res[0][x]['bbox'][2] for x in df_tbex.iloc[:, col] if x >= 0])
        ave_lefts.append(ave_left)
        ave_rights.append(ave_right)
    for row in range(len(df_tbex)):
        ave_top = mymin([table_extraction_res[0][x]['bbox'][1] for x in df_tbex.iloc[row, :] if x >= 0])
        ave_bottom = mymax([table_extraction_res[0][x]['bbox'][3] for x in df_tbex.iloc[row, :] if x >= 0])
        ave_tops.append(ave_top)
        ave_bottoms.append(ave_bottom)
    
    for i in range(len(ave_lefts)-1):
        if ave_rights[i] > ave_lefts[i+1]:
            ave_rights[i] = ave_lefts[i+1]

    if len(ave_lefts) > 0:
        ave_lefts[0] = 0
    if len(ave_rights) > 0:
        ave_rights[-1] = img.width

    # print(ave_lefts)
    # print(ave_rights)
    # print(ave_tops)
    # print(ave_bottoms)
    # 整理剩下的ocr
    for i, text_res in enumerate(ocr_res):
        if ocr_res_placed[i]:
            continue
        
        # print("正在放置", text_res)

        text, x1, y1, x2, y2, x3, y3, x4, y4 = text_res
        center_x = (x1+x3)/2
        center_y = (y1+y3)/2

        # todo:如果centerx在某一列的范围，则位于这一列，否则根据x位置判断需要新增一列
        # todo:如果centery在某一行的范围，则位于这一行，否则根据y位置判断需要新增一行
        # 确定行列
        col_found = None
        col_add = -1
        for col in range(len(df.columns)):
            ave_left = ave_lefts[col]
            ave_right = ave_rights[col]
            if ave_left <= center_x <= ave_right:
                col_found = col
                break
            if center_x < ave_left:
                col_add = col
                break

        if col_found is None:  # 需要在col位置新增列
            if col_add < 0:
                col_add = len(df.columns)
            col_found = col_add

            df.insert(col_add, str(uuid4()), [np.nan]*len(df))

            ave_lefts.insert(col_add, x1)
            ave_rights.insert(col_add, x2)

            # print("新增列：", col_add, df)


        row_found = None
        row_add = -1
        for row in range(len(df)):
            ave_top = ave_tops[row]
            ave_bottom = ave_bottoms[row]
            if ave_top <= center_y <= ave_bottom:
                row_found = row
                break
            if center_y < ave_top:
                row_add = row
                break

        if row_found is None:  # 需要新增行
            if row_add < 0:
                row_add = len(df)
            row_found = row_add

            df1 = df.iloc[:row_add]
            df2 = df.iloc[row_add:]
            df_new_row = pd.DataFrame({col: np.nan for col in df.columns}, index=[row_add])
            df = pd.concat([df1, df_new_row, df2]).reset_index(drop=True)

            ave_tops.insert(row_add, y1)
            ave_bottoms.insert(row_add, y3)
            
            # print("新增行：",row_add, df)

    
        # 已有df，col_found和row_found
        if 0 <= col_found < len(df.columns) and 0 <= row_found < len(df):
            if isinstance(df.iloc[row_found, col_found], str):
                df.iloc[row_found, col_found] = df.iloc[row_found, col_found] + text
            else:
                df.iloc[row_found, col_found] = text
            # print("放置：", row_found, col_found, i)
        else:
            print("Error: 插入失败")

    # for i in range(len(df)):
    #     for j in range(len(df.columns)):
    #         index = int(df.iloc[i,j])
    #         df.iloc[i,j] = ocr_res[index][0] if index >= 0 else np.nan

    print("修改后")
    # print(df)
    df.replace("", np.nan, inplace=True)
    df.dropna(how='all', inplace=True)
    df.dropna(axis=1, how='all', inplace=True)
    df.reset_index(drop=True, inplace=True)
    # df = df.T
    print(df)
    
    # 可能需要调整列名和索引
    return [df]

    return None

def csv2df(csvs):
    dfs = []
    for csv in csvs:
        print(csv)
        df = pd.read_csv(StringIO(csv[0]), header=None)
        dfs.append(df)
        print(df)
    return dfs


if __name__ == "__main__":
    pdf_path = "./files/北京控股有限公司2022年年度报告-部分.pdf" # ok
    # pdf_path = "./files/工作簿2.pdf" 
    # pdf_path = "./files/222.pdf" # 
    # pdf_path = "./files/原始报表.pdf"
    # pdf_path = "./files/处理后的报表.pdf"
    # pdf_path = "./files/北京控股集团有限公司2021年年度报告_55-65.pdf" # no 不支持一页里有多个表格
    # pdf_path = "./files/北京控股集团有限公司2022年半年度报告-部分.pdf" # 营业收入被章遮住了
    # pdf_path = "./files/北京控股有限公司2021年度经审计的合并财务报告_115-121.pdf"
    # pdf_path = "./files/中国电力建设股份有限公司2022年度审计报告-部分.pdf" # 有点歪
    # pdf_path = "./files/周口城投发展集团有限公司2022年审计报告-部分.pdf" # 营业收入被章遮住了
    # pdf_path = "./files/泰州市兴化国有资产投资控股有限公司2020-2022年度经审计的合并及母公司财务报告-部分.pdf"
    # pdf_path = "./files/桂林银行股份有限公司2022年度审计报告-部分.pdf"
    pdf_path = "./files/重庆市渝南资产经营有限公司2022年度经审计的合并及母公司财务报告.pdf"
    tmpDir = r"./tmp/"
    output_path = pdf_path.replace(".pdf", ".xlsx")
    readpdf_scanned(pdf_path, tmpDir, output_path)