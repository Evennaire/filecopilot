# -*- coding: UTF-8 -*-
import shutil
from readExcel import *
from search2 import *
import time

# ============ 读取 ==============

# input: file path
# output: all sheets json
def process_excel(input_path, local_path):
    wb = openpyxl.load_workbook(input_path, data_only=True)  # 防止读取公式而不是数值
    t0 = time.time()

    # gpt获取表格标题中的实体和类型（根据已有本体）
    main_table_title = os.path.split(input_path)[-1]
    table_entity_info = get_entity_from_title(os.path.splitext(main_table_title)[0], ["公司", "资产项", "员工"]) # todo: 企业全局信息
    table_entity = table_entity_info["entity"] if "entity" in table_entity_info else None # todo？ 如果没有实体则不加入实体
    table_entity_label = table_entity_info["label"] if "label" in table_entity_info else "表格"
    # todo: 加入表格其它属性

    dfs = {}
    table_json_quicks = {}
    sheet_names_to_get_quick = []
    dfs_to_get_quick = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        # 跳过隐藏工作表
        if ws.sheet_state == 'hidden':
            print("skip hidden sheet: " + sheet_name)
            continue
        
        t1 = time.time()
        # 1. 读取数据
        df = read_sheet(ws)
        df_origin = read_sheet_origin(ws)

        # 重设行列index，使其从1开始
        df.index = df.index+1
        df.columns = range(1, len(df.columns)+1)
        dfs[sheet_name] = df

        json_path = input_path.replace(".xlsx", f"_quick_{sheet_name}.json")
        if not os.path.exists(json_path):
            sheet_names_to_get_quick.append(sheet_name)
            dfs_to_get_quick.append(df)
        else:
            with open(json_path, 'r', encoding='utf-8') as f:
                table_json_quick = json.load(f)
            table_json_quicks[sheet_name] = table_json_quick

    t2 = time.time()
    print(f"1 read all sheets time: {t2-t1}")

    print("sheet_names_to_get_quick:" + str(sheet_names_to_get_quick))
    # 2. 解析表格结构
    data_list = [df.to_markdown() for df in dfs_to_get_quick]
    gpt_responses = []
    for start_index in range(0, len(data_list), 4):
        end_index = min(start_index + 4, len(data_list))
        gpt_responses.extend(get_table_quick_bulk(data_list[start_index:end_index]))

    for sheet_name, table_json_quick in zip(sheet_names_to_get_quick, gpt_responses):
        print(table_json_quick)
        table_json_quicks[sheet_name] = table_json_quick

        json_path = input_path.replace(".xlsx", f"_quick_{sheet_name}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(table_json_quick, f, ensure_ascii=False, indent=4)
        
    t3 = time.time()
    print(f"2 get all sheet quick tables time: {t3-t2}")

    all_nodes_data = get_all_nodes_with_attributes()

    all_sheets_data = []
    for sheet_name in wb.sheetnames:
        df = dfs[sheet_name]
        table_json_quick = table_json_quicks[sheet_name]
        # 3. 从表格结构转化为完整数据
        table_json_all = get_table_from_quick(input_path, sheet_name, df, table_json_quick, table_entity, table_entity_label, local_path, all_nodes_data)

        # 4. 得到实体间关系
        # res = get_relation(input_path, sheet_name, df_origin, table_json_quick, table_entity, table_entity_label, local_path)
        # print(res)

        all_sheets_data += table_json_all

    print(f"3 from quick get all tables time: {time.time()-t3}")
    print(f"get all sheets data time (s): {time.time() - t0}")
    return all_sheets_data

def convert_to_number_if_possible(s):
    # 规则1: 如果字符串以0开头且长度大于1，保持为字符串
    if s.startswith('0') and len(s) > 1:
        return s

    # 规则2: 处理逗号分隔的数字，尝试去除逗号后转换
    if ',' in s:
        no_comma = s.replace(',', '')
    
        # 规则3: 处理括号表示的负数
        if no_comma.startswith('(') and no_comma.endswith(')'):
            try:
                return -int(no_comma[1:-1])
            except ValueError:
                try:
                    return -float(no_comma[1:-1])
                except ValueError:
                    pass  # 如果转换失败，忽略此规则，继续尝试其他转换
        else:
            try:
                # 尝试将字符串转换为整数
                return int(no_comma)
            except ValueError:
                try:
                    # 如果整数转换失败，尝试将字符串转换为浮点数
                    return float(no_comma)
                except ValueError:
                    # 如果浮点数转换也失败，返回原始字符串
                    return s
    
    try:
        # 尝试将字符串转换为整数
        return int(s)
    except ValueError:
        try:
            # 如果整数转换失败，尝试将字符串转换为浮点数
            return float(s)
        except ValueError:
            # 如果浮点数转换也失败，返回原始字符串
            return s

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
            
            if isinstance(cell_value, (str)):
                cell_value = convert_to_number_if_possible(cell_value)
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

def read_sheet_origin(ws):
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
                cell_value = cell_value

            row_data.append(cell_value)
        sheet_data.append(row_data)

    df = pd.DataFrame(sheet_data)
    # 清洗数据并创建 DataFrame
    # df = clean_and_create_dataframe(sheet_data)
    return df

def get_table_quick_bulk(df_strings, extra_instruction_for_table_parsing=""):
    if len(df_strings) == 0:
        return []
    
    print(df_strings[-1])

    data_list = []
    prompt_used = """
    你是一个专业的表格读取员，拥有对表格内容的强大的语义理解能力。
    以下是一张excel总表，表格中许多项可能为空，表示数据缺失，用null表示。请注意:
    1. 总表里可能包含多个分表，即可能会分成多个主要部分，这些分表很有可能同行并排排列，也可能相隔几行排列，但不会重合。分表中不会再嵌套分表。请正确拆分表格！
    2. 总表或分表有一个表格标题，用table_title字段表示。
    3. 每个分表包含一个二维表格，用table_content字段表示，可认为是一个矩形，包含开始行、结束行、开始列、结束列四个位置参数。包含大量文字、项目名称、重要信息的行列一般都是表格内容的一部分，需要包括在矩形里，注意不要漏掉。
    每个分表有一个表头，表头有横向/纵向两个方向：(1)如果是横向表头，则除表头外的每一行都是一个数据项，表头分别是属性名。(2)如果是纵向表头，则每一列都是一个数据项，表头分别是属性名。一般来说，几个分表可能共用一个表头，表头所在行或列中的数据也应该都不是缺失的，且一般不会是浮点数。标记日期、年份等数据的行通常作为表头。
    你需要输出表格的四个位置参数，根据【表头能否作为同行或同列数据的属性名】来判断表头是横向（或纵向），并输出表头的行号（或列号）。示例格式如下：[start_row, end_row, start_col, end_col, vertical/horizontal, header_row]
    4. 总表或分表的属性信息在table_extra_info字段中表示，它们一般位于二维表格之外，是一些key-value对，例如时间、负责人等。如果一个属性可以被多个分表共享，那么它应该是总表的属性而不是某个分表。请尽可能完整地提取所有属性，并仔细区分该属性属于总表还是分表。一个属性值可能有多个key，请选择最重要的一个，也可能没有key，请自行补充最可能的key，即该值所代表的属性名称。如果value或key能在表格中定位到单元格，请输出单元格的行号和列号,否则用-1表示。示例格式如下：[key, value, key_row, key_col, value_row, value_col]
    其中，所有行号/列号都是从1开始。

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
                "table_content": [start_row, end_row, start_col, end_col, "vertical"/"horizontal", header_row]
            },
            ...
        ]
    }
    请仔细考虑key、表头这些信息的语义后给出完整json，不要有多余字符。
    最后，非常重要：记得拆分表格。标记日期、年份等数据的行通常作为表头。
    """

    prompt = """
你是一个专业的表格读取员，拥有对表格内容的强大的语义理解能力。
以下是一张excel总表，表格中许多项可能为空，表示数据缺失，用null表示。请注意:
1. 总表里可能包含多个分表，即可能会分成多个主要部分，这些分表很有可能同行并排排列，也可能相隔几行排列，但不会重合。分表中不会再嵌套分表。请正确拆分表格！
2. 总表或分表有一个表格标题，用table_title字段表示。
3. 每个分表包含一个二维表格，用table_content字段表示，可认为是一个矩形，包含开始行、结束行、开始列、结束列四个位置参数。示例格式如下：[start_row, end_row, start_col, end_col]
每个分表有一个表头，除表头外的每一行都是一个数据项，表头分别是属性名。一般来说，几个分表可能共用一个表头，表头所在行或列中的数据也应该都不是缺失的，且一般不会是浮点数。含有日期、年份等且没有重复数据的行通常作为表头。
你需要输出表格的四个位置参数，根据【表头能否作为同列数据的属性名，且没有重复项】来判断表头在哪一行。
4. 总表或分表的属性信息在table_extra_info字段中表示，它们一般位于二维表格之外，是一些key-value对，例如时间、负责人等。如果一个属性可以被多个分表共享，那么它应该是总表的属性而不是某个分表。请尽可能完整地提取所有属性，并仔细区分该属性属于总表还是分表。一个属性值可能有多个key，请选择最重要的一个，也可能没有key，请自行补充最可能的key，即该值所代表的属性名称。如果value或key能在表格中定位到单元格，请输出单元格的行号和列号,否则用-1表示。示例格式如下：[key, value, key_row, key_col, value_row, value_col]
其中，所有行号/列号都是从1开始。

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
            "table_content": [start_row, end_row, start_col, end_col],
            "header_row": [header_row1, header_row2, ...]
        },
        ...
    ]
}
请仔细考虑key、表头这些信息的语义后给出完整json，不要有多余字符。
最后，非常重要：记得拆分表格。含有日期、年份等且没有重复数据的行通常作为表头。包含大量文字、项目名称、重要信息的行列一般都是表格内容的一部分，即使对应的表头是空的，也需要包括在表格矩形里，注意不要漏掉。
    """

    example_user = """
|    | 1                                  | 2                | 3          | 4                                          |
|---:|:-----------------------------------|:-----------------|:-----------|:-------------------------------------------|
|  1 |                                    |                  | 北京控股   | LIMITED                                    |
|  2 |                                    | ENTERPRISES      | 有限公司   |                                            |
|  3 | 综合损益表                         |                  |            |                                            |
|  4 |                                    |                  |            | 截至二零二二年十二月三十一日止年度BELJING* |
|  5 |                                    |                  | 二零二二年 | 二零二一年                                 |
|  6 |                                    | 附注             | 千港元     | 千港元                                     |
|  7 |                                    |                  |            | (经重列）                                  |
|  8 | 营业收入                           |                  | 92296553   | 80521838                                   |
| 9 | 销售成本                           |                  | -80007875  | -68191138                                  |
| 10 | 毛利                               |                  | 12288678   | 12330700                                   |
| 11 | 视作出售联营公司部分权益之收益净额 | 22(a)            | 2479698    | 1627382                                    |
| 12 | 2022年年报                         |                  |            |
    """
    example_assistant = """
```json
{
    "table_title": "综合损益表",
    "table_extra_info": [
        ["报告期", "截至二零二二年十二月三十一日止年度", -1, -1, 4, 4],
        ["公司", "北京控股有限公司", -1, -1, 1, 3],
    ],
    "subtables": [
        {
            "table_title": "综合损益表",
            "table_extra_info": [],
            "table_content": [8, 10, 1, 4],
            "header_row": [5,6,7]
        }
    ]
}
```
"""
    example_user2 = """
|    | 1                                  | 2                      | 3                     | 4          | 5                       | 6                    | 7                      | 8                       |
|---:|:-----------------------------------|:-----------------------|:----------------------|:-----------|:------------------------|:---------------------|:-----------------------|:------------------------|
|  1 | 二零二一年十二月三十一日           |                        |                       |            |                         |                      |                        |                         |
|  2 | 经营分部资料（续）                 |                        |                       |            |                         |                      |                        |                         |
|  3 |                                    | 管道                   |                       | 水务及环境 | 固废处理                | 企业及               |                        |                         |
|  4 |                                    | 燃气业务               | 啤酒业务              | 业务       | 业务                    | 其他业务             | 分部间撇销             | 综合                    |
|  5 |                                    | 千港元                 | 千港元                | 千港元     | 千港元                  | 千港元               | 千港元                 | 千港元                  |
|  6 | 分部收入（附注5)销售成本           | (52,462,793)58,094,041 | 12,841,809(8,542,920) |            | 二（7,148,003)9,499,601 |                      |                        | -(68,153,716)80,435,451 |
|  7 | 毛利                               | 5631248                | 4298889               |            | 2351598                 |                      |                        | -12281735               |
| 8 | 经营业务溢利财务费用               | 3139365                | 582826                |            | 1703731                 | (1,225,950)1,551,692 |                        | 二（1,646,388)6,977,614 |
| 9 | 分占下列公司溢利及亏损：合营企业   | (195,014)(10,081)      | -25784                |            | -199640                 | -1225950             |                        | 二（1,646,388)(10,081)  |
| 10 | 联营公司                           | 4583069                | 25989                 | 1720336    | -16852                  |                      |                        | 6312542                 |
| 11 | 税前溢利                           | 7517339                | 583031                | 1720336    | 1487239                 | 325742               | -                      | 11633687                |
| 12 |                                    |                        |                       |            |                         |                      | 北京控股有限公司       | 113                     |
| 13 |                                    |                        |                       |            |                         |                      | 2021年年报             |                         |
"""
    example_assistant2 = """
{
    "table_title": "财务报表附注",
    "table_extra_info": [
        ["报告日期", "二零二一年十二月三十一日", 1, 1, 1, 1],
        ["文档类型", "2021年年报", -1, -1, 13, 7]
    ],
    "subtables": [
        {
            "table_title": "经营分部资料（续）",
            "table_extra_info": [],
            "table_content": [6, 11, 1, 8],
            "header_row": [3, 4, 5]
        }
    ]
}
"""

    for df_string in df_strings:
        history = [construct_user(example_user), construct_assistant(example_assistant), construct_user(example_user2), construct_assistant(example_assistant2), construct_user(df_string)]
        if extra_instruction_for_table_parsing != "":
            history.append(construct_user(extra_instruction_for_table_parsing))
        data_list.append((prompt, history))
    
    # gpt_responses = []
    # for start_index in range(0, len(data_list), 4):
    #     end_index = min(len(data_list), start_index+4)
    #     gpt_responses.extend(gpt4s_bulk(data_list[start_index:end_index], parallel=True, temperature=0, top_p=0.1, response_format={ "type": "json_object" }))

    gpt_responses = gpt4s_bulk(data_list, parallel=global_parallel, temperature=0, top_p=0.1, response_format={ "type": "json_object" })

    table_jsons = []
    for res in gpt_responses:
        table_json = {}
        pattern = r'\{.*\}'
        match = re.search(pattern, res, re.S)
        if match:
            json_str = match.group()
            try:
                table_json = json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"JSON 解析失败：{e}")
                print("解析失败的返回结果：" + res)
                table_json = {'res': f'JSON 解析失败：{e}, 解析失败的返回结果：{res}'}
        else:
            print("未找到匹配json")
            table_json = {'res': f'JSON 解析失败：{e}, 未找到匹配json'}
        print(table_json)
        table_jsons.append(table_json)
    
    return table_jsons

def get_entity_pos_gpt(headers):
    prompt = """
下面是一个二维表格的表头，表格中每一行代表一个实体的所有信息。请从中挑选出最有可能代表该实体名称的一列表头，并直接输出index（index从0开始）。不要有多余信息。
实体可能是：人名、地名、班级、公司名称、项目名称等，行次、序号一般不作为实体。
如果没有明显特征导致识别不出来，默认输出0。
    """
    print(prompt)
    print(headers)
    res = gpt4_api(prompt, [construct_user("['序号', '姓名', '住址']"), construct_assistant("1"),construct_user(str(headers))])
    
    entity_pos = None
    try:
        entity_pos = int(res)
    except Exception as e:
        print(f"int 解析失败：{e}")
        print("解析失败的返回结果：" + res)
    
    return entity_pos

def get_entity_pos_algo(headers, data_cols):
    print(headers)
    # print(data_cols)
    possible_headers = []
    # 判断能否作为实体列
    for i, header in enumerate(headers):
        col = data_cols[i]

        # None的比率不能超过50%
        # 数字比率不超过10%
        # 重复比率不超过20%
        none_num = 0
        numb_num = 0
        for cell in col:
            if cell == None:
                none_num += 1
            if isinstance(cell, (float, int)):
                numb_num += 1
        none_percent = none_num / len(col)
        numb_percent = numb_num / len(col)
        col_without_none = [i for i in col if i!= None]
        reap_percent = (len(col_without_none) - len(list(set(col_without_none)))) / len(col)
        if none_percent < 0.5 and numb_percent < 0.1 and reap_percent < 0.2:
            possible_headers.append(i)
    
    if len(possible_headers) > 0:
        print("可能的实体列:", possible_headers)
        header_index = possible_headers[0]
    else:
        header_index = get_entity_pos_gpt(headers)

    return header_index

def get_entity_from_title(table_title, predefined_labels=[]):
    ontology = get_ontology()
    # print(ontology)
    if "entities" in ontology:
        ontology = ontology["entities"]
    else:
        ontology = []

    prompt = """
    你是一个拥有优秀语义理解能力的实体提取AI，请从Excel文件的标题中提取可能包含的实体（entity）（非文档、表格等概念）和类型（label），以及相关的属性键值对，以json形式返回，如：{{"entity":"高一二班", "label":"班级", "年份":"2023"}}
    以下是一些预定义的实体类型和数据库中已有的实体类型，可从中挑选，也可以新建一个类型：
    {}
    {}
    如果标题中存在非文档、表格等概念的实体名称和类型，则属性中也不应该含文档、表格等概念。如果标题中不存在这样的实体，请用原标题作为实体，"_"作为实体类型。
    """.format(predefined_labels, ontology)
    res = gpt4_api(prompt, [construct_user(table_title)])

    pattern = r'\{\s*"entity":.*\}'
    match = re.search(pattern, res, re.S)
    if match:
        json_str = match.group()
        try:
            res_json = json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败：{e}")
            print("解析失败的返回结果：" + res)
    else:
        print("未找到匹配json")

    print(res_json)
    return res_json


    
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
def get_table_from_quick(file_path, sheet_name, df, table_json_quick, table_entity, table_entity_label, local_path, all_nodes_data):
    print("get_table_from_quick: " + str(file_path) + " " + sheet_name)
    # 分表只是表格划分，不单独作为实体

    results = []

    main_table_title = os.path.split(file_path)[-1]
    print(main_table_title)

    table_extra_info = table_json_quick["table_extra_info"]
    table_extra_info_all = [item for item in table_extra_info]


     # 表格name去重，目前不去重，会合并
    if table_entity != None:

        table_origin_name = table_entity

        data_dict = {item[0]:item[1] for item in table_extra_info}
        data_dict["label"] = table_entity_label

        # entity name去重
        nodes = all_nodes_data[table_origin_name] if table_origin_name in all_nodes_data else []
        # print("重名节点：" + str(nodes))
        merged = False
        for node in nodes:
            # 匹配是同一个实体则合并
            if should_merge(node, data_dict):
                merged = True
                print("与节点合并: "+ str(node))
                table_entity = node["unique_name"]
                break

        if not merged and len(nodes) > 0:
            # 如果已有重名但都不匹配
            old_numbers = []
            for node in nodes:
                match = re.search(r'(_\d+)$', node['unique_name'])
                if match:
                    #underscore_number = 
                    old_numbers.append(int(match.group(1).lstrip('_')))
            
            # 从1开始，old_numbers里缺少的最小值
            new_number = 0
            while new_number in old_numbers:
                new_number += 1
        
            table_entity += f'_{new_number}'
        else:
            table_entity += '_0'
        # print("entity new_name: "+ entity)


    # 分表，实体数据
    all_entity = []
    subtables = table_json_quick["subtables"]
    for subtable in subtables:
        subtable_title = subtable["table_title"]
        subtable_extra_info = subtable["table_extra_info"]
        table_extra_info_all.extend(subtable_extra_info)

        if "table_content" not in subtable:
            print("未找到table_content")
            continue

        if subtable["table_content"] == None:
            print("table_content is None")
            continue

        start_row, end_row, start_col, end_col = subtable["table_content"]
        header_rows = subtable["header_row"]

        # 修正分表范围，不能超出df
        start_row = start_row if start_row > 0 else 1
        start_col = start_col if start_col > 0 else 1
        end_row = end_row if end_row <= df.shape[0] else df.shape[0]
        end_col = end_col if end_col <= df.shape[1] else df.shape[1]
        header_rows = [header_row for header_row in header_rows if header_row <= df.shape[0]]

        # 检查分表是否正确:如果只有一行或一列则不算表格
        if start_row == end_row or start_col == end_col or len(header_rows) == 0:
            continue
        
        headers = [df.iloc[header_row-1, start_col-1:end_col].tolist() for header_row in header_rows]
        header = [" ".join([str(header[i]) for header in headers]) for i in range(len(headers[0]))]
        print(header)
        # todo: 如果header是数字则出错了
        header = [str(i) for i in header]
        # print(header)
        # print()

        # 用gpt重新判断实体在哪一列
        # gpt_row_entity_col = get_entity_pos_gpt(header)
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

            # 过滤所有行都是空的情况
            if all(item is None or item == "" for item in row_data):
                continue

            data_dict = dict(zip(header, row_data))
            # print()
            # print(data_dict)
            
            # print(row_data)

            entity = str(row_data[row_entity_col])
            # print(f"entity: {str(entity)} type: {str(header[row_entity_col])}")
            origin_name = entity

            # entity name去重
            # 查询，并（根据已有属性是否冲突来判断是否合并）
            # node包括label
            nodes = all_nodes_data[origin_name] if origin_name in all_nodes_data else []
            # print("重名节点：" + str(nodes))
            merged = False
            for node in nodes:
                # 匹配是同一个实体则合并
                if False:#should_merge(node, data_dict):
                    merged = True
                    print("与节点合并: "+ str(node))
                    entity = node["unique_name"]
                    break

            if not merged and len(nodes) > 0:
                # 如果已有重名但都不匹配
                old_numbers = []
                for node in nodes:
                    match = re.search(r'(_\d+)$', node['unique_name'])
                    if match:
                        #underscore_number = 
                        old_numbers.append(int(match.group(1).lstrip('_')))

                # 从0开始，old_numbers里缺少的最小值
                new_number = 0
                while new_number in old_numbers:
                    new_number += 1
            
                entity += f'_{new_number}'
            else:
                entity += '_0'
            # print("entity new_name: "+ entity)
            
            # 假设已经加入数据库
            data_dict_with_label = {header[i]: row_data[i] for i in range(len(header)) if i != row_entity_col}
            data_dict_with_label["label"] = [header[row_entity_col]]
            data_dict_with_label["unique_name"] = entity
            data_dict_with_label["name"] = origin_name
            if origin_name in all_nodes_data:
                all_nodes_data[origin_name].append(data_dict_with_label)
            else: 
                all_nodes_data[origin_name] = [data_dict_with_label]
 
            # 构建实体、属性和关系
            nodes = [[entity, "rdf:type", header[row_entity_col]]]
            properties = [[entity, header[i], row_data[i]] for i in range(len(header)) if i != row_entity_col]
            properties.append([entity, "name", origin_name])
            relations = []  # 根据需要构建关系

            # 增加表格属性
            for prop in subtable_extra_info + table_extra_info:
                properties.append([entity, prop[0], prop[1]])
            if table_entity != None:
                properties.append([entity, table_entity_label, table_origin_name])
            # properties.append([entity, "sheet", sheet_name])

            # 构建结果字典
            result = {
                "src": {"src_file_name": main_table_title, "src_file_path": local_path, "src_page": sheet_name, "src_row": row},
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
    # todo: 注意这里加了sheet_num次表格的实体，都是一样的，之后可能会改
    if table_entity != None:
        nodes = [[table_entity, "rdf:type", table_entity_label]]
        properties = []
        relations = []

        for item in table_extra_info_all:
            if len(item) == 6:
                key, value, key_row, key_col, value_row, value_col = item
                properties.append([table_entity, key, value])
        
        properties.append([table_entity, "name", table_origin_name])

        for entity in all_entity:
            entity_name, rdf_type, type = entity
            relations.append([table_entity, type, entity_name])
    

        results.append({
            "src": {"src_file_name": main_table_title, "src_file_path": local_path, "src_page": sheet_name, "src_row": 0},
            "para": None,
            "nodes": nodes,
            "properties": properties,
            "relations": relations
        })
        
    return results


def get_relation(file_path, sheet_name, df_origin, table_json_quick, table_entity, table_entity_label, local_path):
    subtables = table_json_quick["subtables"]
    for subtable in subtables:
        subtable_title = subtable["table_title"]
        subtable_extra_info = subtable["table_extra_info"]

        if "table_content" not in subtable:
            print("未找到table_content")
            continue

        if subtable["table_content"] == None:
            print("table_content is None")
            continue

        start_row, end_row, start_col, end_col = subtable["table_content"]
        header_rows = subtable["header_row"]
        
        # 检查分表是否正确:如果只有一行或一列则不算表格
        if start_row == end_row or start_col == end_col:
            continue

        headers = [df_origin.iloc[header_row-1, start_col-1:end_col].tolist() for header_row in header_rows]
        header = [" ".join([str(header[i]) for header in headers]) for i in range(len(headers[0]))]
        print(header)
        # todo: 如果header是数字则出错了
        header = [str(i) for i in header]
        # print(header)
        # print()

        # 用gpt重新判断实体在哪一列
        data_cols = []
        for col in range(start_col-1, end_col):
            col_data = df_origin.iloc[start_row-1:end_row, col].tolist()
            data_cols.append(col_data)
        gpt_row_entity_col = get_entity_pos_algo(header, data_cols)
        if gpt_row_entity_col != None:
            row_entity_col = gpt_row_entity_col
        else:
            row_entity_col = 0

        entities = []
        for row in range(start_row, end_row+1):
            if row in header_rows:
                continue
            row_data = df_origin.iloc[row-1, start_col-1:end_col].tolist()
            entity = str(row_data[row_entity_col])
            entities.append(entity)
        print("entities:")
        print(entities)
        return entities
            



# ============ 填写 ==============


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

    yield {'progress': 80, 'message': f"识别意图完成，正在查询向量数据库.."}
    
    # STEP 1.2: 查询向量数据库
    for query_row, strategy in zip(query_rows, strategies):
        # print("all strategy: " + strategy)
        contexts, context_contents, contexts_with_metadatas = get_contexts(query_row, strategy, filling_table=True)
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


if __name__ == "__main__":
    # get_entity_from_title("YKY财务信息搜集表", ["公司", "资产项", "员工", "表格"])
    # exit()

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

    json_path = file_path.replace(".xlsx", ".json")
    res = process_excel(file_path, "unknown")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=4)
    
    # 填表
    # fill_excel(file_path)
    
    # 表格理解的额外指令
    # fill_excel(file_path, "末尾几行也算入")

    # get_entity_pos(['中文品名/英文品名', '生产单号', 'PO#', '规格型号', '数量（台）', '箱数（CTNS)', '重量(KGS)', '体积(CBM)', '备件彩盒'])