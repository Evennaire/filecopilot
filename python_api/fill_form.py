# -*- coding: UTF-8 -*-
import time
import shutil
from search2 import *
from read_table import *
from readWord import read_word_document, fill_word_document


# 批量填写表格的搜索流程（只涉及向量搜索）
def get_answer_to_fill(query_all, query_rows, extra_instruction, extra_knowledge):

    start_time = time.time()

    # STEP 0: 读取schema
    schema = get_ontology()
    start_time = log_step_time(start_time, "get_onotology")
    
    contents = []
    # yield {'progress': 80*i/len(query_rows), 'message': f"识别意图{i+1}/{len(query_rows)}，查询向量数据库.."}
    # STEP 1.1: 识别带查询三元组
    strategies = get_strategy_bulk(query_rows, schema, parallel=global_parallel, filling_table=True, reasoning=False, extra_knowledge=extra_knowledge)
    start_time = log_step_time(start_time, "get_strategy")
    print()

    yield {'progress': 60, 'message': f"识别意图完成，正在查询向量数据库.."}
    
    # STEP 1.2: 查询向量数据库
    for query_row, strategy in zip(query_rows, strategies):
        # print("all strategy: " + strategy)
        #! TODO
        contexts, context_contents, contexts_with_metadatas = get_contexts(query_row, strategy, top_k=10, filling_table=True)
        to_log_file("fill", query_row)
        to_log_file("fill", strategy)
        to_log_file("fill", context_contents)
        contents.extend(context_contents.split('\n'))

    start_time = log_step_time(start_time, "get_contexts")
    print("!!向量数据库中查询到的context：" + str(contents))
    print()

    # STEP 3.0: 根据三元组获取节点所有属性
    context_contents_full = []
    entities_name = []

    for content in contents:
        try:
            content_json = json.loads(content.replace("None,", "\"None\",").replace("\'", "\""))
            if isinstance(content_json, (list)) and len(content_json) == 3:
                entity_name = content_json[0]
                subject_name = content_json[2]
                entities_name.append(entity_name)
                entities_name.append(subject_name)
            else:
                context_contents_full.append(" - " + content)
        except Exception as e:
            print(e)
            print("content is not json: "+ content)
            # 向量内容不是三元组，不含node
            pass

    nodes_info, srcs = get_entities_info(entities_name)
    context_contents_full.extend(nodes_info) # node所有信息
    context_contents_full = "\n".join(context_contents_full)
    start_time = log_step_time(start_time, "get_contexts_full")
    print("!!通过图数据库补充的完整context：" + context_contents_full)
    print()

    yield {'progress': 80, 'message': f"向量查询完成，AI自动生成内容中..."}
    # STEP 3: 组成prompt得到答案
    system_str = """
请你扮演一个知识管理系统中的聊天机器人，根据这些从知识库中检索出来的信息条目，简洁清晰地回答用户的任何问题。
向量数据库检索到的段落、实体和关系条目为：
{}
可能需要用到的额外知识有：
{}
{}
    """.format(context_contents_full, extra_knowledge, extra_instruction)#, CQL, graph_answer)

    to_log_file("fill", "system +++++++++++++++")
    to_log_file("fill", system_str)
    to_log_file("fill", "user +++++++++++++++++")
    to_log_file("fill", query_all)
    to_log_file("fill", "+++++++++++++++")

    answer = gpt4_api(system_str, [construct_user(query_all)])
    # answer, token_probs = gpt4_api_logprobs(system_str, [construct_user(query_all)])
    # to_log_file("fill", token_probs)
    start_time = log_step_time(start_time, "get final answer")

    print("!!gpt给出的回答：" + answer)
    to_log_file("fill", "!!gpt给出的回答：" + answer)
    yield {'progress': 100, 'message': answer}


# 按sheet填写
# extra_knowledge: 填表的额外知识，如："Vessel ETD、柜数、柜型来源货代放舱信息，柜数填1；柜号根据FJ#，如生产单号1951没有分柜，柜号就是1,1637-2是1637的第二柜，柜号就写2"
def fill_table_from_quick(file_path, sheet_name, df, table_json_quick, table_extra_info_from_title, tofill_placeholder=None, is_excel=True, extra_knowledge=""):
    to_log_file("fill", "fill_table_from_quick: " + str(file_path) + " " + sheet_name)

    main_table_title = os.path.split(file_path)[-1]
    # print(main_table_title)

    table_extra_info = table_json_quick["table_extra_info"]
    properties = []
    for item in table_extra_info:
        key, value, key_row, key_col, value_row, value_col = item
        

    to_fill_data = {}
    # 分表，每张分表query一次
    subtables = table_json_quick["subtables"]
    for k, subtable in enumerate(subtables, start=1):
        to_log_file("fill", "==============================================================================")
        queries = []

        subtable_title = subtable["table_title"]
        subtable_extra_info = subtable["table_extra_info"]
        
        start_row, end_row, start_col, end_col = subtable["table_content"]
        header_rows = subtable["header_row"]
        
        # 检查分表是否正确:如果只有一行或一列则不算表格
        if start_row == end_row or start_col == end_col:
            continue

        headers = [df.iloc[header_row-1, start_col-1:end_col].tolist() for header_row in header_rows]
        header = [" ".join([str(header[i]) for header in headers]) for i in range(len(headers[0]))]
        # print(header)
        # todo: 如果header是数字则出错了
        # header = [str(i) for i in header]
        # print(header)
        # print()

        # 用gpt重新判断一遍
        data_cols = []
        for col in range(start_col-1, end_col):
            col_data = df.iloc[start_row-1:end_row, col].tolist()
            data_cols.append(col_data)
        gpt_row_entity_col = get_entity_pos_algo(header, data_cols)
        if gpt_row_entity_col != None:
            row_entity_col = gpt_row_entity_col
        else:
            row_entity_col = 0

        # 遍历子表格的每一行
        for row in range(start_row, end_row+1):
            if row in header_rows:
                continue
            row_data = df.iloc[row-1, start_col-1:end_col].tolist()
            entity = row_data[row_entity_col]
            data_row_index = [row] * (end_col - start_col + 1)
            data_col_index = list(range(start_col, end_col+1))

            # 过滤所有行都是空的情况
            if all(item is None for item in row_data):
                continue

            data_dict = dict(zip(header, row_data))
            info_dict = {k:v for k,v in data_dict.items() if v != None and k != None}

            # print(info_dict)
            # print(row_data)
            # print(data_col_index)
            # print(data_row_index)

            # 判断哪个单元格要填写
            query_list = []
            for i in range(len(row_data)):
                if row_data[i] == tofill_placeholder:
                    query_list.append([header[i], data_row_index[i], data_col_index[i]])

            if len(query_list) > 0:
                queries.append([subtable_title, subtable_extra_info, info_dict, query_list])


        table_extra_info_for_subtable = {k:v for k,v, _,_,_,_ in table_extra_info+subtable_extra_info}
        table_extra_info_for_subtable = {**table_extra_info_for_subtable, **table_extra_info_from_title}
        query_all = f"在 {main_table_title} {table_extra_info_for_subtable} 中填写字段：\n"
        query_start = query_all
        query_rows = []
        grid_query_num = 0
        to_fill_grid = []
        for query in queries:
            subtable_title, subtable_extra_info, info_dict, query_list = query

            query_index = list(range(grid_query_num+1, grid_query_num + len(query_list) + 1))
            query_index_strs = [f'[ans{i}]' for i in query_index]
            to_fill_str = {header:query_index_str for query_index_str, [header, row, col] in zip(query_index_strs, query_list)}

            to_fill_grid.extend([[row, col] for [header, row, col] in query_list])

            query_row = f"已知：{info_dict}，待填：{to_fill_str}\n"

            # print(f"query_row: {query_all + query_row}")
            # ans = get_answer2(query_all + query_row) 
            # print(ans)
            # to_fill_data[transform_pos_to_dataitem(query_list[0][1], query_list[0][2])] = ans
            # return {}

            query_all += query_row
            query_rows.append(query_start + query_row)
            grid_query_num += len(query_list)

        extra_instruction = """\n用户会给出查询，其中方括号内ans开头的为待填内容。简单分析，并最终给出key从ans1到ans{}的JSON，例如：{{"ans1": "22", "ans2":"张三", ...}}\n""".format(grid_query_num)
        
        to_log_file("fill", "query_all: " + query_all)

        # 批量查询填写
        ans = 'replace' 
        # ans = get_answer_to_fill(query_all, query_rows, extra_instruction, extra_knowledge)
        # to_log_file("fill", ans)
        for progress_update in get_answer_to_fill(query_all, query_rows, extra_instruction, extra_knowledge):
            if progress_update['progress'] == 100:
                ans = progress_update['message']
                to_log_file("fill", ans)
                break
            else:
                yield {'progress': progress_update['progress']*0.9, 'message': progress_update['message']} 

        pattern = r'\{\s*"ans.*\}'
        match = re.search(pattern, ans, re.S)
        if match:
            json_str = match.group()
            try:
                # 去掉json里可能存在的注释
                lines = json_str.split("\n")
                new_lines = []
                for line in lines:
                    if "//" in line:
                        index = line.find("//")
                        line = line[:index]
                    new_lines.append(line)
                json_str = "\n".join(new_lines)
                # print(json_str)


                ans_json = json.loads(json_str)

                for i in range(grid_query_num):
                    key = "ans"+str(i+1)
                    value = ans_json[key] if key in ans_json else "No Answer"
                    if is_excel:
                        to_fill_data[transform_pos_to_dataitem(to_fill_grid[i][0], to_fill_grid[i][1])] = value
                    else:
                        to_fill_data[','.join([str(i)for i in to_fill_grid[i]])] = value

            except Exception as e:
                print(f"JSON 解析失败：{e}")
                # print("解析失败的返回结果：" + ans)
        else:
            print("未找到匹配json")

        
        to_log_file("fill", "")

        yield {'progress': int(k / len(subtables) * 100), 'message':f"分表{subtable_title}填写完成"} 
        

        
    to_log_file("fill", "to_fill_data: "+str(to_fill_data))
    yield {'progress': 100, 'message':to_fill_data} 



# input: file to be filled
# fill all sheets
# return: filled file
def fill_excel(input_path, extra_instruction_for_table_parsing="", extra_knowledge=""): 

    base_name, extension = os.path.splitext(input_path)
    file_path_cp = base_name + '-filled' + extension
    shutil.copyfile(input_path, file_path_cp)
    # return file_path_cp

    wb = openpyxl.load_workbook(input_path, data_only=True)  # 防止读取公式而不是数值

    t0 = time.time()


    # 根据标题识别实体和属性
    main_table_title = os.path.split(input_path)[-1]
    table_entity_info = get_entity_from_title(os.path.splitext(main_table_title)[0], ["公司", "资产项", "员工"]) # todo: 企业全局信息
    table_entity = table_entity_info["entity"] if "entity" in table_entity_info else None # todo？ 如果没有实体则不加入实体
    table_entity_label = table_entity_info["label"] if "label" in table_entity_info else "表格"
    table_extra_info_from_title = {table_entity_label:table_entity, **{k:v for k, v in table_entity_info.items() if k != "entity" and k != "label"}}

    for i, sheet_name in enumerate(wb.sheetnames, start=1):
        ws = wb[sheet_name]
        # 跳过隐藏工作表
        if ws.sheet_state == 'hidden':
            print("skip hidden sheet: " + sheet_name)
            continue
        
        # 1. 读取数据
        df = read_sheet(ws)

        # 重设行列index，使其从1开始
        df.index = df.index+1
        df.columns = range(1, len(df.columns)+1)

        # 2. 读取表格结构
        json_path = input_path.replace(".xlsx", f"_quick_{sheet_name}.json")

        if not os.path.exists(json_path):
            table_json_quick = get_table_quick_bulk([df.to_markdown()], extra_instruction_for_table_parsing)[0]
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(table_json_quick, f, ensure_ascii=False, indent=4)
        else:
            with open(json_path, 'r', encoding='utf-8') as f:
                table_json_quick = json.load(f)

        yield {'progress': int(i/len(wb.sheetnames) * 0.1 * 100), 'message': f"sheet {sheet_name} 已读取，正在填写..."} 

        # 3. 从表格结构转化为完整数据
        for progress_update in fill_table_from_quick(input_path, sheet_name, df, table_json_quick, table_extra_info_from_title, extra_knowledge=extra_knowledge):
            if progress_update['progress'] == 100:
                to_fill_data = progress_update['message']
            else:
                yield {'progress': int(progress_update['progress'] * i/len(wb.sheetnames)), 'message': progress_update['message']} 
        

        wb = openpyxl.load_workbook(file_path_cp)
        sheet = wb[sheet_name]
        for cell, value in to_fill_data.items():
            sheet[cell] = value
        wb.save(file_path_cp)

        yield {'progress': int(i/len(wb.sheetnames) * 100), 'message': f"sheet {sheet_name} 已完成"} 

    print(f"fill all sheets time (s): {time.time() - t0}")
    yield {'progress': 100, 'message': file_path_cp} 



def fill_word(input_path, output_path, extra_instruction_for_table_parsing=""):
    t0 = time.time()
    print('start fill word from func print')
    yield {'progress': 0, 'message': 'start fill word!'}
    # return
    document_ordered_content, document_ordered_content_pos = read_word_document(input_path)
    # write_tables_to_excel(document_ordered_content, output_path)
    # print(document_ordered_content)
    # print(document_ordered_content_pos)

    # main: 填写或修改文本+表格 ================
    # document_ordered_content[0] = "哈哈哈哈"
    # document_ordered_content[5][3][1] = "hahaha"  # 第3列第1行

    # 先填写表格
    dfs = []
    for content, pos in zip(document_ordered_content, document_ordered_content_pos):
        if isinstance(content, pd.DataFrame):
            print(content)

            # 1. gpt解析表格结构
            df = content
            # 重设行列index，使其从1开始
            df.index = df.index+1
            df.columns = range(1, len(df.columns)+1)

            json_path = input_path.replace(".docx", f"_quick_table{pos[1]}.json")

            if True: # not os.path.exists(json_path):
                table_json_quick = get_table_quick_bulk([df.to_markdown()], extra_instruction_for_table_parsing)[0]
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(table_json_quick, f, ensure_ascii=False, indent=4)
            else:
                with open(json_path, 'r', encoding='utf-8') as f:
                    table_json_quick = json.load(f)

            # 填表
            table_extra_info_from_title = {} #{'公司名称': '北京控股', '单位': '亿港元'}
            extra_knowledge = """
净利润=年内溢利
税前利润=利润总额
营业毛利率=毛利/营业收入
应占合营企业、联营公司溢利=合营企业+联营公司
期间费用=销售及分销费用+管理费用+其他经营费用净额+财务费用-银行利息收入，所有计算后转换成正数表示
1千港元=0.00001亿港元
涉及长公式建议列出式子后，逐个处理运算符以增加正确率，如：X=1+2-5=3-5=-2
            """

            for progress_update in fill_table_from_quick(input_path, "?", df, table_json_quick, table_extra_info_from_title, "xxx", is_excel=False, extra_knowledge=extra_knowledge):
                if progress_update['progress'] == 100:
                    to_fill_data = progress_update['message']
                else:
                    print(progress_update)
                    yield {'progress': int(progress_update['progress'] * 0.8), 'message': progress_update['message']} 

            print(to_fill_data)
            for k,v in to_fill_data.items():
                row, col = [int(i) for i in k.split(',')]
                df[col][row] = v
            
            df.index = df.index-1
            df.columns = range(0, len(df.columns))
            
            dfs.append(df)
            print(content)

    # 根据表格填写相邻文本
    for i, (content, pos) in enumerate(zip(document_ordered_content, document_ordered_content_pos)):
        if isinstance(content, str) and "xxx" in content:
            # 文本模板
            yield {'progress': 90, 'message': 'AI 正在生成分析文本..'} 
            
            # schema = get_ontology()
            # knowledge = []
            # query_example = [
            #     "核心经营业务",
            #     "盈利能力的影响因素",
            #     "公司盈利水平",
            #     "营业收入",
            #     "参股公司",
            # ]

            # query_list = gpt4_api(f"你是一位财务分析报告专家，请你分析以下财务报告模板，从中提取财务报告写作中会用到的关键词，用于从数据库中查询相关数据。你需要按照格式严格返回一个 Python List 格式的字符串，用于后续代码分析中, 一个可能的格式如下：{str(query_example)}。", [construct_user("模板如下：" + content)])
            
            # print(query_list)
            # query_list = eval(query_list)
            
            # for query in query_list:
            #     strategy = None#get_strategy(query, schema)
            #     _, _, contexts = get_contexts(query, strategy, top_k=10)            
            #     knowledge.append(str([item["metadata"] for item in contexts]))
            with open('test.txt', 'r', encoding='utf-8') as f:
                knowledge = f.read()

            new_content = gpt4_api(f"你是一位财务分析报告专家，请你根据以下规则、提供的模板与知识库生成相应文段。\n\n规则：1. 使用【表格知识库】与【额外知识库】中的数据填充模板中的xxx字段。\n2. 填充结果是【确定语气】的陈述性语句。如果知识库中不存在符合要求的数据，导致填充内容包含“不确定”的无效信息，你需要在结果中删去这句话。\n3. 你需要根据【实际数据】生成分析性的文段，保证文段语义与实际情况相符。\n4. 你可以根据知识库中【未被使用的数据】生成其他语段，但使用的数据与分析过程必须【符合实际】。\n模板如下：{content}, 额外知识库如下：{knowledge}", [construct_user("\n".join([df.to_markdown() for df in dfs]))], temperature=0.4)

            checked_content = gpt4_api(f"你是一位财务分析报告专家，请你检查生成的文段是否符合如下规则，在必要时修改相关文段。\n\n规则：1. 使用【表格知识库】与【额外知识库】中的数据填充模板中的xxx字段。\n2. 填充结果是【确定语气】的陈述性语句。如果知识库中不存在符合要求的数据，导致填充内容包含“不确定”的无效信息，你需要在结果中删去这句话。\n3. 你需要根据【实际数据】生成分析性的文段，保证文段语义与实际情况相符。\n4. 你可以根据知识库中【未被使用的数据】生成其他语段，但使用的数据与分析过程必须【符合实际】。\n不要删除原有的重要信息，如主营业务等。直接输出修改后的文段结果，不要输出额外过程。",[construct_user(new_content)], temperature=0.4)
   
            document_ordered_content[i] = checked_content


    # =======================================
    fill_word_document(input_path, output_path, document_ordered_content, document_ordered_content_pos)
    print(f"total time of filling word: {time.time() - t0}")
    yield {'progress': 100, 'message': '填写完成！'}


if __name__ == "__main__":

    # 填excel

    # file_path = "./files/发货联系单.xlsx"
    # file_path = "./files/LS六月报表.xlsx"
    # file_path = "./files/高一二班学生信息统计表.xlsx"
    # file_path = "./files/LS财务信息搜集表.xlsx"
    file_path = "./files/test.xlsx"
    # file_path = "./files/YKY财务信息搜集表_short.xlsx"
    # file_path = "./files/LS财务信息搜集表_short.xlsx"
    file_path = "./files/北京控股有限公司2022年年度报告-部分.xlsx"
    # file_path = "./files/原始报表.xlsx"
    file_path = "./files/北京控股有限公司2021年度经审计的合并财务报告_115-121.xlsx"

    if(os.path.splitext(file_path)[1] == '.xls'):
        convert_xls_to_xlsx(file_path)
        os.remove(file_path)
        file_path +='x'
    
    
    fill_excel(file_path)

    # # 填word
    # input_path = "./files/盈利模板.docx"
    # excel_path = input_path.replace(".docx", ".xlsx")
    # json_path = input_path.replace(".docx", ".json")

    # output_path = "./files/test.docx"
    # for update_progress in fill_word(input_path, output_path):
    #     if update_progress['progress'] == 100:
    #         print(update_progress['message'])
    #     else:
    #         print(update_progress)
    
    
    # 表格理解的额外指令
    # fill_excel(file_path, "末尾几行也算入")

    # get_entity_pos(['中文品名/英文品名', '生产单号', 'PO#', '规格型号', '数量（台）', '箱数（CTNS)', '重量(KGS)', '体积(CBM)', '备件彩盒'])
