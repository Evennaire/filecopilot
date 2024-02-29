# fitz, pymupdf
import os
import fitz
from ocr import ocr_api
from utils import *
import pandas as pd
from io import StringIO
from openpyxl import load_workbook

def fix_markdown_table(md_table):
    # 将输入的Markdown表格字符串分割成行
    lines = md_table.strip().split('\n')
    
    # 确定最大列数
    max_columns = 0
    for line in lines:
        column_count = line.count('|')
        if column_count > max_columns:
            max_columns = column_count
    
    # 修正每一行，确保列数相同
    fixed_lines = []
    for line in lines:
        current_count = line.count('|')
        # 如果当前行的列数少于最大列数，添加缺失的列
        if current_count < max_columns:
            line += '|' * (max_columns - current_count)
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

    dfs = []
    for i, imgPath in enumerate(imgs):
        print(f"page {i+1} / {len(imgPath)}")
        ocr_res = ocr_api(imgPath)
        print(ocr_res)

        # ocr_res --gpt--> excel表格 --> json 入库
        prompt = """
        以上是一个pdf的OCR识别结果，请帮忙根据语义整理成表格形式。注意：
        1. 表格包括标题、附注和表格主体，主体包括表头和数据行。表头需要符合语义逻辑。标题和附注放在前几行，需要补齐剩余列使得与下面的表头的列数一致。
        2. 单位如港元、人民币等一般不会单独作为一个单元格，需要和项目名合并，或增加一列标明该行的单位；附注也应该是单独一列
        2. 不应出现值完全为空的表列。
        3. 必须保证每行的列数相等。
        请适当整理并修正错别字、换行导致识别分开等错误，然后以markdown形式输出表格
        """

        gpt_res = gpt4_api(prompt, [construct_user(ocr_res)], model='gpt-4-turbo-preview', temperature=0, top_p=0.45)
        print(gpt_res)


        # 从Markdown内容中移除```字符
        markdown_content = gpt_res.strip('```').strip('markdown')
        markdown_content = fix_markdown_table(markdown_content)

        # 使用pandas读取Markdown格式的字符串
        # 
        df = pd.read_table(
            StringIO(markdown_content.replace(' ', '')), 
            sep="|",
            index_col=0,
            on_bad_lines='skip',
            # keep_default_na=False
        ).dropna(
            axis=1,
            how='all'
        ).iloc[1:]
        # print(df)
        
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
    


if __name__ == "__main__":
    pdf_path = "./files/北京控股有限公司2022年年度报告-部分.pdf"
    tmpDir = r"./tmp/"
    output_path = "./files/test.xlsx"
    readpdf_scanned(pdf_path, tmpDir, output_path)

    # 入库
