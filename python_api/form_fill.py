import shutil
from readExcel import *
from search2 import *
import time

# input: file path
# output: all sheets json
def process_excel(input_path):
    wb = openpyxl.load_workbook(input_path, data_only=True)  # 防止读取公式而不是数值
    all_sheets_data = []
    t0 = time.time()

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        # 跳过隐藏工作表
        if ws.sheet_state == 'hidden':
            print("skip hidden sheet: " + sheet_name)
            continue
        
        t1 = time.time()
        # 1. 读取数据
        df = read_sheet(ws)

        # 重设行列index，使其从1开始
        df.index = df.index+1
        df.columns = range(1, len(df.columns)+1)

        t2 = time.time()
        print(f"1 read sheet {sheet_name} time: {t2-t1}")
        # 2. 读取表格结构
        json_path = input_path.replace(".xlsx", f"_quick_{sheet_name}.json")
        table_json_quick = get_table_quick(df.to_string())
        print(table_json_quick)

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(table_json_quick, f, ensure_ascii=False, indent=4)
        
        # with open(json_path, 'r', encoding='utf-8') as f:
        #     table_json_quick = json.load(f)

        t3 = time.time()
        print(f"2 get sheet {sheet_name} quick table time: {t3-t2}")
        # 3. 从表格结构转化为完整数据
        table_json_all = get_table_from_quick(input_path, sheet_name, df, table_json_quick)

        t4 = time.time()
        print(f"3 get sheet {sheet_name} all table time: {t4-t3}")
        all_sheets_data += table_json_all

    print(f"get all sheets data time (s): {time.time() - t0}")
    return all_sheets_data
        

def read_sheet(ws):
    sheet_data = []
    for row in ws.iter_rows():
        row_data = []
        for cell in row:
            cell_value = cell.value
            if isinstance(cell_value, (int, float)):  # Check if cell value is a number
                cell_value = excel_date_to_formatted_string(cell_value)
                if cell_value == 'num':
                    cell_value = cell.value
            
            # 删去空白字符
            if isinstance(cell_value, (str)):
                cell_value = cell_value.lstrip().rstrip()
                cell_value = re.sub("[\t]", "", cell_value)
                cell_value = re.sub("\s+", " ", cell_value)

            row_data.append(cell_value)
        sheet_data.append(row_data)

    df = pd.DataFrame(sheet_data)
    # 清洗数据并创建 DataFrame
    # df = clean_and_create_dataframe(sheet_data)
    return df


# def get_table(file_path):
#     read_res = read_all_sheets_without_gpt(file_path).to_string()
#     print(read_res)
#     prompt = """
#         你是一个优秀的表格读取员，拥有对表格内容的语义理解能力。
#         以下是一张待填的excel表格，表格中许多项是空的，表示待填，请用null表示。里面可能包含多个分表。每个分表可能包含一个二维表格，除二维表格之外可能含有额外补充的表格信息。请注意:
#         1. 二维表格可以认为其中有一行/列为表头，其余为表格内容，table_2D中的每个键值对的列表对应表格内容的一行或一列，每一项中的value为表格内容，key是提取出的表头信息。
#         2. 列表补充信息的一个value可能有多个key，请选择最重要的一个，也可能没有key，请自行补充最可能的key。
#         现在请输出一个json，每个object是一张分表，格式大致如下：
#         [
#             {
#                 "table_info": <string>,
#                 "table_2D": [
#                     [
#                         [key, value, key_row, key_col, value_row, value_col],
#                         [key, value, key_row, key_col, value_row, value_col],
#                         ...
#                     ],
#                     [
#                         [key, value, key_row, key_col, value_row, value_col],
#                         [key, value, key_row, key_col, value_row, value_col],
#                         ...
#                     ],
#                     ...
#                 ],
#                 "table_extra_info": [
#                     [key, value, key_row, key_col, value_row, value_col],
#                     ...
#                 ]
#             }
#         ]
#         其中，key_row, key_col, value_row, value_col请用从0开始的index表示。请仔细考虑语义后给出完整json，不要有多余字符。

#     """
#     res = gpt4_api(prompt, [construct_user(read_res)])
#     pattern = r'\[.*\]'
#     match = re.search(pattern, res, re.S)
#     if match:
#         json_str = match.group()
#         try:
#             table_json = json.loads(json_str)
#         except json.JSONDecodeError as e:
#             print(f"JSON 解析失败：{e}")
#             print("解析失败的返回结果：" + res)
#     else:
#         print("未找到匹配json")

#     print(table_json)
#     return table_json

def get_table_quick(df_string):
    print(df_string)
    prompt = """
        你是一个专业的表格读取员，拥有对表格内容的强大的语义理解能力。
        以下是一张excel总表，表格中许多项可能为空，表示数据缺失，请用null表示。
        总表里可能包含多个分表，这些分表可能同行并排排列，也可能相隔几行排列，但不会重合。总表也可能含有该表的属性信息。每个分表可能包含一个二维表格，也可能含有该表的属性信息。分表中不会再嵌套分表。请注意:
        1. 总表或分表有一个表格标题，用table_title字段表示
        2. 分表的二维表格，用table_content字段表示，可认为是一个矩形，包含开始行、结束行、开始列、结束列四个位置参数。每个分表有一个表头，表头有横向/纵向两个方向：(1)如果是横向表头，则除表头外的每一行都是一个数据项，代表一个实体的所有属性信息，表头分别是它的属性名，其中有一列指示了该实体的名字。(2)如果是纵向表头，则每一列都是一个数据项，代表一个实体的所有属性信息，表头分别是它的属性名，其中有一行指示了该实体的名字。
        一般来说，代表实体名字的列或行中的数据应该都不是缺失的，且没有重复项；几个分表可能共用一个表头，表头所在行或列中的数据也应该都不是缺失的，且一般不会是浮点数。
        你需要输出表格的四个位置参数，根据【表头能否作为同行或同列数据的属性名】来判断表头是横向（或纵向），并输出表头的行号（或列号），同时判断实体名字的列号（或行号），示例格式如下：[start_row, end_row, start_col, end_col, vertical/horizontal, header_row, entity_col]
        3. 总表或分表的属性信息一般位于二维表格的前面或后面，是一些key-value对，用table_extra_info字段表示。一个value可能有多个key，请选择最重要的一个，也可能没有key，请自行补充最可能的key，即该值所代表的属性名称。如果value或key能在表格中定位到单元格，请输出单元格的行号和列号,否则用-1表示。示例格式如下：[key, value, key_row, key_col, value_row, value_col]
        其中，所有行号/列号都是从1开始的。

        现在请输出一个表示总表和其中分表的json，格式大致如下：
        {
            "table_title": <string>,
            "table_extra_info": [
                [key, value, key_row, key_col, value_row, value_col],
                ...
            ],
            "subtables": [
                {
                    "table_title": <string>,
                    "table_extra_info": [
                        [key, value, key_row, key_col, value_row, value_col],
                        ...
                    ]
                    "table_content": [start_row, end_row, start_col, end_col, "vertical"/"horizontal", header_row, entity_col]
                },
                ...
            ]
        }
        请仔细考虑key、表头这些信息的语义后给出完整json，不要有多余字符。

    """
    res = gpt4_api(prompt, [construct_user(df_string)], temperature=0.1, top_p=0.1)
    pattern = r'\{.*\}'
    match = re.search(pattern, res, re.S)
    if match:
        json_str = match.group()
        try:
            table_json = json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败：{e}")
            print("解析失败的返回结果：" + res)
    else:
        print("未找到匹配json")

    print(table_json)
    return table_json

def get_entity_pos(headers):
    prompt = """
    下面是一个二维表格的表头，表格中每一行代表一个实体的所有信息。请从中挑选出最有可能代表该实体名称的一列表头，并直接输出index（index从0开始）。不要有多余信息。
    """
    res = gpt4_api(prompt, [construct_user("['序号', '姓名', '住址']"), construct_assistant("1"),construct_user(str(headers))])
    
    entity_pos = None
    try:
        entity_pos = int(res)
    except Exception as e:
        print(f"int 解析失败：{e}")
        print("解析失败的返回结果：" + res)
    
    return entity_pos

    
def transform_pos_to_dataitem(row, col):
    # input: 1, 2
    # output: B1
    row -= 1
    col -= 1

    # 将列索引转换为字母（A, B, C, ...）
    def get_column_letter(col_idx):
        letter = ''
        while col_idx >= 0:
            letter = chr(col_idx % 26 + 65) + letter
            col_idx = col_idx // 26 - 1
        return letter

    # 将行索引转换为行号（从1开始）
    row_number = row + 1

    # 合并行号和列字母
    return get_column_letter(col) + str(row_number)

def should_merge(old_entity, new_entity):
    """
    比较两个实体的关键属性，决定是否应该合并它们。

    :param entity1: 第一个实体的属性字典。
    :param entity2: 第二个实体的属性字典。
    :param key_attributes: 用于比较的关键属性列表。
    :return: 如果应该合并这两个实体，则为True；否则为False。
    """
    # 全都不应该合并
    return False

    excluded = ["path", "name"]

    for attr in new_entity:
        if attr in excluded:
            continue
        # 如果任一关键属性不存在于两个实体中，跳过比较
        if attr not in old_entity:
            continue

        # 如果关键属性值不同，不合并
        if new_entity[attr] != old_entity[attr]:
            return False

    # 所有关键属性都匹配，合并
    return True


# 返回正式json，无gpt
def get_table_from_quick(file_path, sheet_name, df, table_json_quick):
    print("get_table_from_quick: " + str(file_path) + " " + sheet_name)
    # 分表只是表格划分，不单独作为实体

    all_nodes_data = get_all_nodes_with_attributes()

    results = []

    main_table_title = os.path.split(file_path)[-1]
    print(main_table_title)

    table_extra_info = table_json_quick["table_extra_info"]

    # 分表，实体数据
    all_entity = []
    subtables = table_json_quick["subtables"]
    for subtable in subtables:
        subtable_title = subtable["table_title"]
        subtable_extra_info = subtable["table_extra_info"]
        table_extra_info.extend(subtable_extra_info)

        if "table_content" not in subtable:
            print("未找到table_content")
            continue

        start_row, end_row, start_col, end_col, direction, header_row, entity_col = subtable["table_content"]

        # todo: 根据direction翻转表格

        # 检查分表是否正确:如果只有一行或一列则不算表格
        if start_row == end_row or start_col == end_col:
            continue
        
        # 如果entity超出范围，默认设置为第一列
        if entity_col > end_col or entity_col < start_col:
            entity_col = start_col

        header = df.iloc[header_row-1, start_col-1:end_col].tolist()
        print()
        # todo: 如果header是数字则出错了
        header = [str(i) for i in header]
        # print(header)
        # print()

        row_entity_col = entity_col - start_col
        # 用gpt重新判断一遍
        gpt_row_entity_col = get_entity_pos(header)
        if gpt_row_entity_col != None:
            row_entity_col = gpt_row_entity_col

        # 遍历子表格的每一行
        for row in range(start_row, end_row+1):
            if row == header_row:
                continue
            row_data = df.iloc[row-1, start_col-1:end_col].tolist()

            # 过滤所有行都是空的情况
            if all(item is None for item in row_data):
                continue

            data_dict = dict(zip(header, row_data))
            print()
            print(data_dict)
            data_dict_with_label = {header[i]: row_data[i] for i in range(len(header)) if i != row_entity_col}
            data_dict_with_label["label"] = [header[row_entity_col]]
            
            # print(row_data)

            entity = str(row_data[row_entity_col])
            print(f"entity: {str(entity)} type: {str(header[row_entity_col])}")
            origin_name = entity

            # entity name去重
            # 查询，并（根据已有属性是否冲突来判断是否合并）
            # node包括label
            nodes = all_nodes_data[origin_name] if origin_name in all_nodes_data else []
            # print("重名节点：" + str(nodes))
            merged = False
            for node in nodes:
                # 匹配是同一个实体则合并
                if should_merge(node, data_dict):
                    merged = True
                    print("与节点合并: "+ str(node))
                    entity = node["name"]
                    break

            if not merged and len(nodes) > 0:
                # 如果已有重名但都不匹配
                old_numbers = []
                for node in nodes:
                    match = re.search(r'(_\d+)$', node['name'])
                    if match:
                        #underscore_number = 
                        old_numbers.append(int(match.group(1).lstrip('_')))
                
                # 从1开始，old_numbers里缺少的最小值
                new_number = 1
                while new_number in old_numbers:
                    new_number += 1
            
                entity += f'_{new_number}'
                print("entity new_name: "+ entity)
 
            # 构建实体、属性和关系
            nodes = [[entity, "rdf:type", header[row_entity_col]]]
            properties = [[entity, header[i], row_data[i]] for i in range(len(header)) if i != row_entity_col]
            properties.append([entity, "origin_name", origin_name])
            relations = []  # 根据需要构建关系

            # 构建结果字典
            result = {
                "file": {"name": main_table_title, "path": file_path},
                "pos": [sheet_name, row],
                "para": data_dict,
                "nodes": nodes,
                "properties": properties,
                "relations": relations
            }
            # print(json.dumps(result, indent=4, ensure_ascii=False))
            # print(result)
            # print()
            results.append(result)

            # 记录entity
            all_entity.extend(nodes)
    


    # 表格属性
    # todo: gpt判断表格代表的实体和类型（根据已有本体）
    # todo: 注意这里加了sheet_num次整张表格的实体，都是一样的，之后可能会改
    table_entity = os.path.splitext(main_table_title)[0]
    nodes = [[table_entity, "rdf:type", "表格"]]
    properties = []
    relations = []

    for item in table_extra_info:
        key, value, key_row, key_col, value_row, value_col = item
        properties.append([table_entity, key, value])
    
    # todo: 表格name去重
    properties.append([table_entity, "origin_name", table_entity])

    for entity in all_entity:
        entity_name, rdf_type, type = entity
        relations.append([table_entity, type, entity_name])
    

    results.append({
        "file": {"name": main_table_title, "path": file_path},
        "pos": [sheet_name, 0],
        "para": None,
        "nodes": nodes,
        "properties": properties,
        "relations": relations
    })
        
    return results


# def fill_table(table_json):
#     to_fill_data = {}
#     for table in table_json:
#         table_info = table["table_info"]
#         for kv_1D in table["table_extra_info"]:
#             pass
        
#         for items in table["table_2D"]:
#             known_info = {k:v for k, v, _, _, _, _ in items if v != None}
#             for kv_2D in items:
#                 k, v, key_row, key_col, value_row, value_col = kv_2D
#                 if v == None:
#                     query = f"""
#                     在 {table_info,} 中，已知以下字段：{known_info}
#                     填写该字段：{str(k)} :
#                     """
#                     print(query)
#                     ans = "replace"#get_answer(query)
#                     print(ans)

#                     to_fill_data[transform_pos_to_dataitem(value_row, value_col)] = ans
                    
#     return to_fill_data


# 按sheet填写
def fill_table_from_quick(file_path, sheet_name, df, table_json_quick):
    print("fill_table_from_quick: " + str(file_path) + " " + sheet_name)

    main_table_title = os.path.split(file_path)[-1]
    # print(main_table_title)

    table_extra_info = table_json_quick["table_extra_info"]
    properties = []
    for item in table_extra_info:
        key, value, key_row, key_col, value_row, value_col = item


    to_fill_data = {}
    # 分表，每张分表query一次
    subtables = table_json_quick["subtables"]
    for subtable in subtables:
        print("==============================================================================")
        queries = []

        subtable_title = subtable["table_title"]
        subtable_extra_info = subtable["table_extra_info"]

        start_row, end_row, start_col, end_col, direction, header_row, entity_col = subtable["table_content"]

        # todo: 根据direction翻转表格

        # 检查分表是否正确:如果只有一行或一列则不算表格
        if start_row == end_row or start_col == end_col:
            continue
        
        # 如果entity超出范围，默认设置为第一列
        if entity_col > end_col or entity_col < start_col:
            entity_col = start_col

        header = df.iloc[header_row-1, start_col-1:end_col].tolist()
        # print()
        # todo: 如果header是数字则出错了
        header = [str(i) for i in header]
        # print(header)
        # print()

        row_entity_col = entity_col - start_col
        # 用gpt重新判断一遍
        gpt_row_entity_col = get_entity_pos(header)
        if gpt_row_entity_col != None:
            row_entity_col = gpt_row_entity_col

        # 遍历子表格的每一行
        for row in range(start_row, end_row+1):
            if row == header_row:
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

            query_list = []
            for i in range(len(row_data)):
                if row_data[i] == None:
                    query_list.append([header[i], data_row_index[i], data_col_index[i]])

            queries.append([subtable_title, subtable_extra_info, info_dict, query_list])


        table_extra_info_for_subtable = {k:v for k,v, _,_,_,_ in table_extra_info+subtable_extra_info}
        query_all = f"在 {main_table_title} {table_extra_info_for_subtable} 中填写字段：\n"
        grid_query_num = 0
        to_fill_grid = []
        for query in queries:
            subtable_title, subtable_extra_info, info_dict, query_list = query

            query_index = list(range(grid_query_num+1, grid_query_num + len(query_list) + 1))
            query_index_strs = [f'[ans{i}]' for i in query_index]
            to_fill_str = {header:query_index_str for query_index_str, [header, row, col] in zip(query_index_strs, query_list)}

            to_fill_grid.extend([[row, col] for [header, row, col] in query_list])

            query_row = f"已知字段：{info_dict}，待填字段：{to_fill_str}\n"

            # print(f"query_row: {query_all + query_row}")
            # ans = get_answer2(query_row) 
            # print(ans)
            # return {}

            query_all += query_row
            grid_query_num += len(query_list)

        query_all += """\n带序号的方括号内为待填内容。结果以key从1到grid_query_num的JSON返回，例如：{"ans1": "22", "ans2":"张三"}。不要有额外信息。\n"""
        
        print("query_all: " + query_all)

        # todo
        # ans = 'replace' 
        ans = get_answer2(query_all)
        print(ans)

        pattern = r'\{.*\}'
        match = re.search(pattern, ans, re.S)
        if match:
            json_str = match.group()
            try:
                ans_json = json.loads(json_str)

                for i in range(grid_query_num):
                    key = "ans"+str(i+1)
                    value = ans_json[key] if key in ans_json else "No Answer"
                    to_fill_data[transform_pos_to_dataitem(to_fill_grid[i][0], to_fill_grid[i][1])] = value

            except json.JSONDecodeError as e:
                print(f"JSON 解析失败：{e}")
                print("解析失败的返回结果：" + ans)
        else:
            print("未找到匹配json")
        
        print()
        

        
    print("to_fill_data: "+str(to_fill_data))
    return to_fill_data

 

# input: file to be filled
# fill all sheets
# return: filled file
def fill_excel(input_path):

    base_name, extension = os.path.splitext(input_path)
    file_path_cp = base_name + '-copy' + extension
    shutil.copyfile(input_path, file_path_cp)

    wb = openpyxl.load_workbook(input_path, data_only=True)  # 防止读取公式而不是数值

    t0 = time.time()

    for sheet_name in wb.sheetnames:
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

        # table_json_quick = get_table_quick(df.to_string())
        # print(table_json_quick)
        # with open(json_path, 'w', encoding='utf-8') as f:
        #     json.dump(table_json_quick, f, ensure_ascii=False, indent=4)
        
        with open(json_path, 'r', encoding='utf-8') as f:
            table_json_quick = json.load(f)

        # 3. 从表格结构转化为完整数据
        to_fill_data = fill_table_from_quick(input_path, sheet_name, df, table_json_quick)

        wb = openpyxl.load_workbook(file_path_cp)
        sheet = wb[sheet_name]
        for cell, value in to_fill_data.items():
            sheet[cell] = value
        wb.save(file_path_cp)

    print(f"fill all sheets time (s): {time.time() - t0}")


if __name__ == "__main__":
    # file_path = "./files/发货联系单.xlsx"
    # file_path = "./files/YKY.xlsx"
    # file_path = "./files/高一二班学生信息统计表.xlsx"
    file_path = "./files/被投企业财务信息搜集表.xlsx"

    if(os.path.splitext(file_path)[1] == '.xls'):
        convert_xls_to_xlsx(file_path)
        os.remove(file_path)
        file_path +='x'

    # json_path = file_path.replace(".xlsx", ".json")
    # res = process_excel(file_path)
    # with open(json_path, 'w', encoding='utf-8') as f:
    #     json.dump(res, f, ensure_ascii=False, indent=4)
    
    # 填表
    fill_excel(file_path)


    # get_entity_pos(['中文品名/英文品名', '生产单号', 'PO#', '规格型号', '数量（台）', '箱数（CTNS)', '重量(KGS)', '体积(CBM)', '备件彩盒'])
        
    # table_json = {}
    # with open(json_path, 'r', encoding='utf-8') as f:
    #     table_json = json.load(f)
    # print(table_json)
    # to_fill_data = fill_table(table_json)

    # print(to_fill_data)

