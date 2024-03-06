# fitz, pymupdf
import os
import fitz
from ocr import ocr_api
from utils import *
import pandas as pd
from io import StringIO
from openpyxl import load_workbook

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

    # ocr_res = ocr_api(imgs[0])
    # md = ocr_to_markdown(ocr_res, col_align_tolerance=40, row_align_tolerance=20)
    # print(md)
    # return

    ocrs = []
    for i, imgPath in enumerate(imgs):
        print(f"page {i+1} / {len(imgPath)}")
        ocr_res = ocr_api(imgPath)
        if ocr_res == None:
            raise Exception
        ocrs.append(ocr_res)

    # ocr_res --gpt--> excel表格 --> json 入库
    data_list = []
    prompt = """
输入一个pdf的OCR识别结果，请帮忙根据语义整理成表格形式。注意：
1. 表格包括标题和表格主体。主体包括表头和数据行。标题位于第一行，主要说明表格的用途、属性等，需要补齐剩余列使得与下面的表头的列数一致。表头需要包含重要的有区分的语义信息，如不同年份、不同时期等，与下面的数据行对应对齐。
2. 单位如港元、人民币等一般不会单独作为一个单元格，需要和项目名合并，或增加一列标明该行的单位；附注也应该是单独一列
2. 不应出现值完全为空的表列。
3. 必须保证每行的列数相等。
请适当整理并修正错别字、换行导致识别分开等错误，然后以markdown格式输出表格，分隔符为|
    """
    for ocr_res in ocrs:
        data_list.append((prompt, [construct_user(ocr_res)]))
    
    # 并行调用gpt
    gpts_res = gpt4s_bulk(data_list)
    for start_index in range(0, len(data_list), 4):
        end_index = min(len(data_list), start_index+4)
        gpts_res.extend(gpt4s_bulk(data_list[start_index:end_index]))
    # 3min 和4min25左右报了这个错
    
    # gpts_res = []
    # for ocr_res in ocrs:
    #     md = ocr_to_markdown(ocr_res, col_align_tolerance=50, row_align_tolerance=15)
    #     gpts_res.append(md)

    dfs = []
    for gpt_res in gpts_res:

        # # gpt_res = turbo_api(prompt, [construct_user(ocr_res)], temperature=0, top_p=0.45)
        # gpt_res = gpt4_api(prompt, [construct_user(ocr_res)], model='gpt-4-turbo-preview', temperature=0, top_p=0.2)
        # # , response_format={ "type": "json_object" })
        print(gpt_res)


        # 从Markdown内容中移除```字符
        markdown_content = gpt_res.strip('```').strip('markdown')
        markdown_content = fix_markdown_table(markdown_content, sep='|')
        markdown_content = '\n'.join([line for line in markdown_content.split('\n') if not '---' in line])

        print(markdown_content)

        # 使用pandas读取Markdown格式的字符串
        # 
        df = pd.read_table(
            StringIO(markdown_content.replace(' ', '')), 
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
        
        # 处理DataFrame：移除空白列和行，重置index
        # df = df.dropna(axis=1, how='all') # 移除全是NaN的列
        # df = df.dropna(axis=0, how='all') # 移除全是NaN的行
        # df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x) # 去除每个单元格两侧的空格
        # df.reset_index(drop=True, inplace=True)
        # print("----")
        # print(df)
        # print("----")

        dfs.append(df)
    
    # 保存DataFrame到Excel文件
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for i, df in enumerate(dfs):
            print(f"writing df {i+1} / {len(dfs)}... :{df}")
            df.to_excel(writer, header=False, index=False, sheet_name=f'Sheet{i}')

def ocr_to_markdown(ocr_results, col_align_tolerance=50, row_align_tolerance=10):
    # print(ocr_results)
    # Preprocess: Sort by pos_top to prepare for row grouping
    sorted_by_top = sorted(ocr_results, key=lambda x: x[3])
    
    # Group texts by rows considering align_tolerance
    rows = []
    current_row = [sorted_by_top[0]]
    for text, left, right, top, bottom in sorted_by_top[1:]:
        if abs(top - current_row[-1][3]) <= row_align_tolerance:
            current_row.append((text, left, right, top, bottom))
        else:
            rows.append(current_row)
            current_row = [(text, left, right, top, bottom)]
    rows.append(current_row)  # Add the last row

    item_to_row_index = {}
    # Sort each row's elements by pos_left to prepare for column grouping
    for i, row in enumerate(rows):
        rows[i] = sorted(row, key=lambda x: x[1])
        for item in rows[i]:
            item_to_row_index[str(item)] = i

    for row in rows:
        print(row)
    
    # Determine columns by checking alignment of left and right and center positions within each row
    # 因为单元格可能是左对齐、右对齐和居中对齐
    # 找出所有可能对齐的列，然后优先对齐数量多(或对齐方式相同?)的列
    cols = []
    for row in rows:
        for item in sorted(row, key=lambda x: x[1]):  # Sort row items by left position
            possible_aligned_col_indices = []
            # placed = False
            
            for col_index, col in enumerate(cols):
                if abs(item[1] - col[0][1]) <= col_align_tolerance \
                    or abs(item[2] - col[0][2]) <= col_align_tolerance \
                    or abs((item[1]+item[2])/2 - (col[0][1]+col[0][2])/2) <= col_align_tolerance \
                :
                    possible_aligned_col_indices.append(col_index)
                    # col.append(item)
                    # placed = True
                    # break
            
            if len(possible_aligned_col_indices) > 0:
                longest_col_index = possible_aligned_col_indices[0]
                for i in possible_aligned_col_indices[1:]:
                    
                    if len(list(set([item_to_row_index[str(item)] for item in cols[i]]))) > len(list(set([item_to_row_index[str(item)] for item in cols[longest_col_index]]))):
                        longest_col_index = i

                cols[longest_col_index].append(item)
            else:
                cols.append([item])
    
    cols = sorted(cols, key=lambda x: x[0][1]) # left排序

    # 删除空余的columns
    for col_index, col in enumerate(cols):
        if col_index==0:
            continue

        for move_toward_col_index in range(col_index-1, -1, -1):
            print("try move to ", move_toward_col_index)
            movable = True
            for item in col:
                row_index = item_to_row_index[str(item)]
                if row_index in [item_to_row_index[str(toward_item)] for toward_item in cols[move_toward_col_index]]:
                    movable = False
            
            if not movable:
                move_toward_col_index += 1
                break
            

        print("movable col:", move_toward_col_index) 
        if move_toward_col_index < col_index and move_toward_col_index > -1:
            print("moving:")
            cols[move_toward_col_index].extend(col)
            cols[col_index] = []

    cols = [sublist for sublist in cols if len(sublist) > 0]

    col_num = len(cols)
    item_to_col_index = {}
    for i, col in enumerate(cols):
        # cols[i] = sorted(col, key=lambda x: x[3]) # top排序
        for item in cols[i]:
            item_to_col_index[str(item)] = i


    print()
    print('columns:')
    for col in cols:
        print(col)

    # Normalize rows to have the same number of columns and fill missing cells with empty strings
    table = []
    for row in rows:
        table_row = [("",0,0,0,0)]*col_num
        for item in row:
            col_index = item_to_col_index[str(item)]
            new_item = (table_row[col_index][0] + item[0], item[1], item[2], item[3], item[4])
            table_row[col_index] = new_item
        table.append(table_row)
    
    print(table)

    # # 额外处理1：取消大部分为空的列，即如果一列里只有一个数据，且它的左右两边有空位，则删除这一列，把这个数据移到旁边
    # table = remove_sparse_columns(table)

    # Convert to Markdown
    markdown_table = "```markdown"

    for row in table:
        markdown_row = "| "
        for item in row:
            text = item[0]
            markdown_row += text + " | "
        markdown_table += markdown_row + "\n"

    markdown_table += "```"
    return markdown_table


def remove_sparse_columns(table):
    col_num = len(table[0])  # 假设所有行的列数相同，以第一行为基准获取总列数
    to_remove = []  # 存储要删除的列索引
    moves = []  # 存储要移动的数据项（行索引、原列索引、目标列索引）

    for col_j in range(col_num):
        col_cnt_not_none = 0
        row_not_none = -1
        for i, row in enumerate(table):
            if row[col_j] != "":  # 假设空值表示为""
                col_cnt_not_none += 1
                row_not_none = i

        if col_cnt_not_none == 1:
            # 检测左边是否有列可以移动到，且不是要删除的列
            if col_j > 0 and col_j - 1 not in to_remove:
                moves.append((row_not_none, col_j, col_j - 1))
            # 否则，如果右边有列，且不是最后一列，移动到右边的列
            elif col_j < col_num - 1:
                moves.append((row_not_none, col_j, col_j + 1))
            to_remove.append(col_j)

    # 移动数据项
    for move in moves:
        row, old_col, new_col = move
        table[row][new_col] = table[row][old_col]
        table[row][old_col] = ""  # 清空原位置

    # 删除列，从右向左删除，以避免索引混乱
    for col_j in sorted(to_remove, reverse=True):
        for row in table:
            del row[col_j]

    return table


if __name__ == "__main__":
    pdf_path = "./files/北京控股有限公司2022年年度报告-部分.pdf"
    tmpDir = r"./tmp/"
    output_path = "./files/test.xlsx"
    readpdf_scanned(pdf_path, tmpDir, output_path)