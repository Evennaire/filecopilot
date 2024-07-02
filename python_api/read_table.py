# -*- coding: UTF-8 -*-
from readExcel import *
from graph_database import *
from grounding import *
from db_manager import DBManager
from formula import Formula
import time

# input: file path
# output: all sheets json
def process_excel(input_path, local_path, database_name, use_old_quick=True):
    wb = openpyxl.load_workbook(input_path, data_only=True)  # 防止读取公式而不是数值
    t0 = time.time()

    # gpt获取表格标题中的实体和类型（根据已有本体）
    main_table_title = os.path.split(input_path)[-1]
    table_entity_info = get_entity_from_title(os.path.splitext(main_table_title)[0], ["公司", "资产项", "员工"]) # todo: 企业全局信息
    table_entity = table_entity_info["entity"] if "entity" in table_entity_info else None # todo？ 如果没有实体则不加入实体
    table_entity_label = table_entity_info["label"] if "label" in table_entity_info else "表格"
    # todo: 加入表格其它属性

    # 1. 读取表格数据
    dfs = {}
    dfs_origin = {}
    table_json_quicks = {}
    sheet_names_to_get_quick = []
    dfs_to_get_quick = []
    # omited_intervals_to_get_quick = []
    row_mappings_to_get_quick = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        # 跳过隐藏工作表
        if ws.sheet_state == 'hidden':
            print("skip hidden sheet: " + sheet_name)
            continue
        
        t1 = time.time()
        df = read_sheet(ws)
        df_origin = read_sheet(ws, keep_format=True)

        # 重设行列index，使其从1开始
        df.index = df.index+1
        df.columns = range(1, len(df.columns)+1)
        df_origin.index = df_origin.index+1
        df_origin.columns = range(1, len(df_origin.columns)+1)

        dfs[sheet_name] = df
        dfs_origin[sheet_name] = df_origin

        # # 用索引遍历 df 的行，log每相邻两行的相似度
        # for index in range(0, len(df.index)-1):
        #     row1 = df.iloc[index].values
        #     row2 = df.iloc[index+1].values
        #     sim = row_similarity(row1, row2)
        #     to_log_file(f"row {index+1} and row {index+2} similarity: {sim} {'***' if sim < 0.85 else ''}")

        json_path = input_path.replace(".xlsx", f"_quick_{sheet_name}.json")
        if not use_old_quick or not os.path.exists(json_path):
            sheet_names_to_get_quick.append(sheet_name)

            brief_df, row_mapping = get_brief_df(df)
            # dfs_to_get_quick.append(df)
            dfs_to_get_quick.append(brief_df)
            # omited_intervals_to_get_quick.append(deleted_intervals)
            row_mappings_to_get_quick.append(row_mapping)
            
        else:
            with open(json_path, 'r', encoding='utf-8') as f:
                table_json_quick = json.load(f)
            table_json_quicks[sheet_name] = table_json_quick

    t2 = time.time()
    print(f"1 read all sheets time: {t2-t1}")

    # 2. 解析表格结构
    print("sheet_names_to_get_quick:" + str(sheet_names_to_get_quick))
    data_list = [df.to_markdown() for df in dfs_to_get_quick]
    gpt_responses = []
    for start_index in range(0, len(data_list), 4):
        end_index = min(start_index + 4, len(data_list))
        gpt_responses.extend(get_table_quick_bulk(data_list[start_index:end_index]))

    for sheet_name, row_mapping, table_json_quick in zip(sheet_names_to_get_quick, row_mappings_to_get_quick, gpt_responses):
        # print(table_json_quick)
        # to_log_file(f"row mapping: {row_mapping}", print_log=True)
        if row_mapping:
            table_json_quick = recover_quick_json(table_json_quick, row_mapping)
            to_log_file(f"recovered quick json: {table_json_quick}")
        table_json_quicks[sheet_name] = table_json_quick

        json_path = input_path.replace(".xlsx", f"_quick_{sheet_name}.json")
        # DBManager.add_table(table_json_quick)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(table_json_quick, f, ensure_ascii=False, indent=4)
        
    t3 = time.time()
    print(f"2 get all sheet quick tables time: {t3-t2}")

    # 3. 从表格结构转化为完整数据
    # all_nodes_data = get_all_nodes_with_attributes()
    all_nodes_data = {}
    all_sheets_data = []
    all_formulas_with_src = []
    all_sheets_info = []
    for sheet_name in wb.sheetnames: 
        if wb[sheet_name].sheet_state == 'hidden':
            print("skip hidden sheet: " + sheet_name)
            continue
        df = dfs[sheet_name]
        df_origin = dfs_origin[sheet_name]
        table_json_quick = table_json_quicks[sheet_name]
        
        table_json_all, formulas_with_src, sheet_info = get_table_from_quick(input_path, sheet_name, df, df_origin, table_json_quick, table_entity, table_entity_label, local_path, all_nodes_data, database_name)

        all_sheets_data += table_json_all
        all_formulas_with_src += formulas_with_src
        all_sheets_info.append(sheet_info)

    print(f"3 from quick get all tables time: {time.time()-t3}")
    print(f"get all sheets data time (s): {time.time() - t0}")
    return all_sheets_data, all_formulas_with_src, all_sheets_info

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

def read_sheet(ws, keep_format=False):
    sheet_data = []
    last_non_empty_row_index = -1  # 记录最后一个非空行的索引

    # 创建一个字典来存储合并单元格的信息
    merged_cells = {}
    for merged_cell in ws.merged_cells.ranges:
        merged_value = ws[merged_cell.min_row][merged_cell.min_col-1].value
        for row in range(merged_cell.min_row, merged_cell.max_row + 1):
            for col in range(merged_cell.min_col, merged_cell.max_col + 1):
                merged_cells[(row, col)] = merged_value

    for index, row in enumerate(ws.iter_rows()):
        row_data = []
        is_empty_row = True
        for cell in row:
            # 检查当前单元格是否在合并单元格字典中
            if (cell.row, cell.column) in merged_cells:
                cell_value = merged_cells[(cell.row, cell.column)]
            else:
                cell_value = cell.value
            # if isinstance(cell_value, (int, float)):  # Check if cell value is a number
            cell_value = excel_date_to_formatted_string(cell_value)
            if not keep_format:
                if isinstance(cell_value, (str)):
                    cell_value = convert_to_number_if_possible(cell_value)
                # 删去空白字符
                if isinstance(cell_value, (str)):
                    cell_value = cell_value.lstrip().rstrip()
                    cell_value = re.sub("[\t]", "", cell_value)
                    cell_value = re.sub("\s+", " ", cell_value)

            if cell_value not in [None, '', ' ']:  # 检测到非空单元格
                is_empty_row = False
            row_data.append(cell_value)

        if not is_empty_row:
            last_non_empty_row_index = index
        sheet_data.append(row_data)

    # 截取到最后一个非空行
    sheet_data = sheet_data[:last_non_empty_row_index + 1]

    df = pd.DataFrame(sheet_data)
    # 清洗数据并创建 DataFrame
    # df = clean_and_create_dataframe(sheet_data)
    return df

def row_similarity(row1, row2):
    def str2number(value):
        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                try:
                    return float(value)
                except ValueError:
                    pass
        return value
    # 逐一比较单元格数据【类型】的相似度，不考虑数值大小
    # - 如果两个都是空值，记为1
    # - 如果两个都是不同类型的空值（如None, ''），记为0.8
    # - 如果只有一个是空值，记为0.5
    # - 数值分为整数和浮点数，整数和浮点数之间的相似度记为0.5，同类型的相似度记为1
    # - 对于字符串，先判断能否转换为数字，如果能转换为数字，按照数值的相似度计算；但是数值和能转换为数值的字符串之间的相似度要再次乘以0.5
    # - 对于转换失败的字符串，考虑指标包括：含有多少数字，是否有非ascii字符，是否含有空格，长度
    #   公式为：1 - (数字数相似度 + 是否有非ascii字符 + 是否有空格 + 长度相似度) / 4
    # - 同类型的相似度记为1（如时间、布尔等）
    # - 其他情况，不同类型的相似度记为0
    sim_sum = 0
    weighted_len = 0
    empty_weight = 0.5 # 空单元格权重较低
    L = min(len(row1), len(row2))
    for i in range(L):
        cell1 = row1[i]
        cell2 = row2[i]
        weight = 1
        sim = 0
        if cell1 is None and cell2 is None:
            sim = 1
            weight = empty_weight
        elif not cell1 and not cell2:
            sim = 0.8
            weight = empty_weight
        elif cell1 in [None, '', ' '] or cell2 in [None, '', ' ']: # 此时不把0视为空值
            sim = 0.5
        elif cell1 == cell2:
            sim = 1
        else:
            convert_penalty = 1 if isinstance(cell1, (int, float)) == isinstance(cell2, (int, float)) else 0.5
            cell1, cell2 = str2number(cell1), str2number(cell2)
            if isinstance(cell1, (int, float)) and isinstance(cell2, (int, float)):
                sim0 = 1 if type(cell1) == type(cell2) else 0.5
                zero_penalty = 1 if cell1 != 0 and cell2 != 0 else 0.9
                sim = sim0 * zero_penalty * convert_penalty
            elif isinstance(cell1, (str)) and isinstance(cell2, (str)):
                digit_cnt1 = sum([1 for c in cell1 if c.isdigit()])
                digit_cnt2 = sum([1 for c in cell2 if c.isdigit()])
                digit_diff = 0 if digit_cnt1 == digit_cnt2 else abs(digit_cnt1 - digit_cnt2) / max(digit_cnt1, digit_cnt2) * 0.6
                ascii_diff = (cell1.isascii() != cell2.isascii())
                space_diff = (len(cell1.split()) != len(cell2.split()))
                len_diff = abs(len(cell1) - len(cell2)) / max(len(cell1), len(cell2)) * 0.6
                sim = 1 - (digit_diff + ascii_diff + space_diff + len_diff) / 4
            elif type(cell1) == type(cell2):
                sim = 1

        weighted_len += weight
        sim_sum += sim * weight
    return sim_sum / weighted_len if weighted_len else 0

def find_similar_intervals(df, min_length=10, threshold=0.85):
    """找到所有满足条件的连续区间"""
    intervals = []
    start = None
    for index in range(len(df.index) - 1):
        row1 = df.iloc[index].values
        row2 = df.iloc[index + 1].values
        sim = row_similarity(row1, row2)
        
        if sim > threshold:
            if start is None:
                start = index
        else:
            if start is not None and (index - start + 1) >= min_length:
                intervals.append((start, index))
            start = None
    
    # 检查最后一个区间
    if start is not None and (len(df.index) - start) >= min_length:
        intervals.append((start, len(df.index) - 1))
    
    return intervals # 闭区间

def get_brief_df(df, num_start_rows=3, num_end_rows=3, min_cells=2000):
    """从DataFrame中提取关键行，并返回删除的区间列表，只有单元格数大于min_cells时执行"""
    if df.size < min_cells:
        return df, None
    
    intervals = find_similar_intervals(df)
    to_log_file(f"intervals: {intervals}", print_log=True)
    rows = set()
    deleted_intervals = []
    row_mapping = []
    last_end = -1
    # 添加第一个区间之前的所有行
    if intervals:
        rows.update(range(0, intervals[0][0]))

    for start, end in intervals:
        # 按比例增加保留的首行数
        num_start_rows += min((end - start + 1) // 5, 10)
        # 添加区间之间的所有行
        if last_end != -1 and start > last_end + 1:
            rows.update(range(last_end + 1, start))
        
        # 添加区间的首尾几行
        rows.update(range(start, min(start + num_start_rows, end + 1)))
        rows.update(range(max(end - num_end_rows + 1, start), end + 1))

        # 计算删除的区间
        if end - start + 1 > num_start_rows + num_end_rows:
            # 注意： deleted_intervals + 1，以和1-indexed的行号对应
            deleted_intervals.append((start + num_start_rows + 1, end - num_end_rows + 1))
        
        last_end = end
    
    # 添加最后一个区间后的所有行
    if last_end != -1 and last_end + 1 < len(df):
        rows.update(range(last_end + 1, len(df)))
    
    sorted_rows = sorted(rows)
    brief_df = df.iloc[sorted_rows]
    brief_df.index = range(1, len(brief_df) + 1) # 1-indexed
    
    row_mapping = [0] + [row + 1 for row in sorted_rows] # 1-indexed
    # return brief_df, deleted_intervals
    return brief_df, row_mapping

def recover_quick_json(json_quick, row_mapping):
    """
    根据行映射列表，更新JSON字典中所有与行号相关的值。
    """
    # 更新表格额外信息中的行号
    for item in json_quick.get("table_extra_info", []):
        # 更新key_row和value_row
        item[2] = row_mapping[item[2]]  # key_row
        item[4] = row_mapping[item[4]]  # value_row

    # 更新每个子表格中的行号
    for subtable in json_quick.get("subtables", []):
        # 更新子表格额外信息中的行号
        for item in subtable.get("table_extra_info", []):
            item[2] = row_mapping[item[2]]  # key_row
            item[4] = row_mapping[item[4]]  # value_row
        
        # 更新header_rows
        subtable["header_rows"] = [row_mapping[row] for row in subtable["header_rows"]]
        
        # 更新data_area
        start_row, end_row, start_col, end_col = subtable["data_area"]
        subtable["data_area"] = [row_mapping[start_row], row_mapping[end_row], start_col, end_col]

    return json_quick   

def get_table_quick_bulk(df_strings, extra_instruction_for_table_parsing=""):
    if len(df_strings) == 0:
        return []
    
    print(df_strings[0])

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
    prompt_202403 = """
你是一个专业的表格读取员，拥有对表格内容的强大的语义理解能力。
以下是一张excel总表，表格中许多项可能为空，表示数据缺失，用null表示。请注意:
1. 总表里可能包含多个分表，即可能会分成多个主要部分，这些分表很有可能同行并排排列，也可能相隔几行排列，但不会重合。分表中不会再嵌套分表。请正确拆分表格！
2. 总表或分表有一个表格标题，用table_title字段表示。
3. 每个分表包含一个二维表格，用data_area字段表示，可认为是一个矩形，包含开始行、结束行、开始列、结束列四个位置参数。示例格式如下：[start_row, end_row, start_col, end_col]
每个分表有一个表头，除表头外的每一行都是一个数据项，表头分别是属性名。一般来说，几个分表可能共用一个表头，表头所在行或列中的数据也应该都不是缺失的，且一般不会是浮点数。含有日期、年份等且没有重复数据的行通常作为表头。
你需要输出表格的四个位置参数，根据【表头能否作为同列数据的属性名，且没有重复项】来判断表头在哪一行。
4. 总表或分表的属性信息在table_extra_info字段中表示，它们一般位于二维表格之外，是一些key-value对，例如时间、负责人等。请尽可能完整地提取所有属性，并仔细区分该属性属于总表还是分表。你还需要遵照这些要求：
(1) 如果一个属性可以被多个分表共享，那么它应该是总表的属性而不是某个分表。
(2) 一个属性值可能有多个key，请选择最重要的一个；也可能没有key，请自行补充最可能的key，即该值所代表的属性名称。如果value或key能在表格中定位到单元格，请输出单元格的行号和列号，否则用-1表示。
(3) key尽可能简洁通用，便于在不同表格之间配对比较，如“时间”“公司”“单位”等；如果value是日期，格式统一为yy-MM-dd( HH:mm:ss)，具体时刻若不存在或为0则省略。
(4) 最后，属性信息会被分为两类：
    - Core Attributes，这类属性对数据的归属和比较具有决定性影响。改变这些属性会改变数据的基本意义或其分析上的相关性。例如，如果表格的名称、公司名或日期不同，那它们通常代表着不同的数据域；
    - Auxiliary Attributes，这类属性虽然为数据提供额外的上下文或细节，但它们的变化通常不会改变数据的归属或比较的可能性。例如，单位（可以进行转换统一）、表格编号（在存在表格名称等核心属性时，编号通常属于辅助信息）、经办人（和数据含义不直接相关）等，都不会影响数据的基本归属和比较。
基于这样的标准，你需要给每个属性信息打上标签："core"/"auxiliary"。
(5) table_extra_info字段的示例格式如下：[key, value, key_row, key_col, value_row, value_col, "core"/"auxiliary"]。

表格所有行号/列号都是从1开始。 

现在请输出一个表示总表和其中分表的json，格式大致如下：
{
    "table_title": <string>,
    "table_extra_info": [
        [key, value, key_row, key_col, value_row, value_col, "core"/"auxiliary"],
        ...
    ],
    "subtables": [
        {
            "table_title": <string>,
            "table_extra_info": [
                [key, value, key_row, key_col, value_row, value_col, "core"/"auxiliary"],
                ...
            ]
            "data_area": [start_row, end_row, start_col, end_col],
            "header_rows": [header_row1, header_row2, ...]
        },
        ...
    ]
}
请仔细考虑key、表头这些信息的语义后给出完整json，不要有多余字符。
最后，非常重要：记得拆分表格。含有日期、年份等且没有重复数据的行通常作为表头。包含大量文字、项目名称、重要信息的行列一般都是表格内容的一部分，即使对应的表头是空的，也需要包括在表格矩形里，注意不要漏掉。
    """

# 连续的数值单元格都应该归入某个分表，尽量不要遗漏。
    prompt = """你是一个很专业的表格读取员，拥有对表格内容的强大的语义理解能力。
以下是一张excel总表，表格中许多项可能为空，表示数据缺失，用null表示。请注意:
1. 总表里可能包含多个分表，即可能会分成多个主要部分，这些分表很有可能同行并排排列，也可能相隔几行排列，但不会重合。分表中不会再嵌套分表。请正确拆分表格！

2. 总表或分表有一个表格标题，用table_title字段表示。

3. 每个分表都有表头，注意需满足以下几点要求：
(1) 分表中，除表头外的每一行都是有效数据；表头可能只有一行，也可能包括多行，用header_rows列表标出；表头的核心判断依据为：表头行中的内容能够作为同列数据的属性或标签。
(2) 如果某一行中有很多空单元格或浮点数，那么这一行一般不能作为表头。
(3) 表头一般不在分表的data_area范围内。
(4) 在很多时候，后面的分表会和之前的分表共用表头。
(5) 主要内容为日期、年份等且没有重复数据的行通常属于表头。

4. 每个分表包含一个二维的数据区域（通常和表头不重叠），用data_area字段表示，可以认为是一个矩形，包含开始行、结束行、开始列、结束列四个位置参数。示例格式如下：[start_row, end_row, start_col, end_col]。对于行数很多的数据区域，也一定要包括所有的数据行，不能遗漏，data_area中间允许有空行。

5. 总表或分表的属性信息在table_extra_info字段中表示，它们一般位于二维数据区域之外，是一些key-value对，例如时间、制表人等。请尽可能完整地提取所有属性，并仔细区分该属性属于总表还是分表。你还需要遵照这些要求：
(1) 如果一个属性可以被多个分表共享，那么它应该是总表的属性而不是某个分表。
(2) 一个属性值可能有多个key，请选择最重要的一个；也可能没有key，请自行补充最可能的key，即该值所代表的属性名称。如果value或key能在表格中定位到单元格，请输出单元格的行号和列号，否则用-1表示。
(3) 同一table_extra_info列表内的key【不能重复】，否则这些单元格应该被纳入表头或数据，而不是属性信息。
(4) key尽可能简洁通用，便于在不同表格之间配对比较，如“时间”“公司”“单位”等；如果value是日期，格式统一为yy-MM-dd( HH:mm:ss)，具体时刻若不存在或为0则省略。
(5) 最后，属性信息会被分为两类：
    - Core Attributes，这类属性对数据的归属和比较具有决定性影响。改变这些属性会改变数据的基本意义或其分析上的相关性。例如，如果表格的名称、公司名或日期不同，那它们通常代表着不同的数据域；
    - Auxiliary Attributes，这类属性虽然为数据提供额外的上下文或细节，但它们的变化通常不会改变数据的归属或比较的可能性。例如，单位（可以进行转换统一）、表格编号（在存在表格名称等核心属性时，编号通常属于辅助信息）、经办人（和数据含义不直接相关）等，都不会影响数据的基本归属和比较。
基于这样的标准，你需要给每个属性信息打上标签："core"/"auxiliary"。
(6) table_extra_info字段的示例格式为：[key, value, key_row, key_col, value_row, value_col, "core"/"auxiliary"]。

表格所有行号/列号都是从1开始。表格太长的时候，可能省略部分格式重复的行。

现在请输出一个表示总表和其中分表的各种信息的json，格式大致如下：
{
    "table_title": <string>,
    "table_extra_info": [
        [key, value, key_row, key_col, value_row, value_col, "core"/"auxiliary"],
        ...
    ],
    "subtables": [
        {
            "table_title": <string>,
            "table_extra_info": [
                [key, value, key_row, key_col, value_row, value_col, "core"/"auxiliary"],
                ...
            ],
            "header_rows": [header_row1, header_row2, ...],
            "data_area": [start_row, end_row, start_col, end_col]
        },
        ...
    ]
}
请仔细考虑数据、表头这些信息的语义后给出完整json，不要有多余字符。
最后，非常重要：记得拆分表格。含有日期、年份等且没有重复数据的行通常作为表头。包含大量文字、项目名称、重要信息的行列一般都是表格内容的一部分，即使对应的表头是空的，也需要包括在数据区域里，注意不要漏掉。"""

    example_user = """
|    | 1                                            | 2          | 3            | 4                                                    | 5            | 6            |
|---:|:---------------------------------------------|:-----------|:-------------|:-----------------------------------------------------|:-------------|:-------------|
|  1 | 资产负债表                                    |            |              |                                                      |              |              |
|  2 | LS公司                                       |            |              | 2023-05-31 00:00:00                                  |              | 单位：元     |
|  3 | 资 产                                        | 期末余额    | 上年年末余额  | 负债和所有者权益(或股东权益)                            | 期末余额     | 上年年末余额 |
|  4 | 流动资产：                                   |            |               | 流动负债：                                           |              |              |
|  5 | 货币资金                                     | 1775770.69 | 455724.23     | 短期借款                                             | 2460760      | 0            |
|  6 | 以公允价值计量且其变动计入当期损益的金融资产    | 0          | 1502126.42    | 以公允价值计量且其变动计入_x000D_ 当期损益的金融负债    | 0            | 0            |
|  7 | 其他非流动资产                               |            |               | 其他权益工具                                         | 0            | 0            |
|  8 | 非流动资产合计                               | 1453726.1  | 1430898.52    | 其中：优先股                                         | 0            | 0            |
|  9 |                                              |            |              | 永续债                                               | 0            | 0            |
| 10 |                                              |            |              | 所有者权益(或股东权益)合计                           | 1915648.11   | 4264378.17   |
| 11 | 资产总计                                     | 4845097.41 | 4573310.57   | 负债和所有者权益(或股东权益)总计                     | 4845097.41   | 4573310.57   |
| 12 | 制表人：                                     | 负责人：    |              | 财务负责人：                                         | 单位负责人： |              |
    """
    example_assistant = """
```json
{
    "table_title": "资产负债表",
    "table_extra_info": [
        ["公司", "LS公司", -1, -1, 2, 1, "core"],
        ["时间", "2023-05-31", -1, -1, 2, 4, "core"]
    ],
    "subtables": [
        {
            "table_title": "资产负债表-资产",
            "table_extra_info": [],
            "header_rows": [3],
            "data_area": [4, 11, 1, 3]
        },
        {
            "table_title": "资产负债表-负债",
            "table_extra_info": [],
            "header_rows": [3],
            "data_area": [4, 11, 4, 6]
        }
    ]
}
```
"""
    example_user2 = """
|    | 1                                  | 2                      | 3                     | 4          | 5                       | 6                    | 7                      | 8                       |
|---:|:-----------------------------------|:-----------------------|:----------------------|:-----------|:------------------------|:---------------------|:-----------------------|:------------------------|
|  1 | 二零二一年十二月三十一日             |                        |                       |            |                         |                      |                        |                         |
|  2 | 经营分部资料                        |                        |                       |            |                         |                      |                        |                         |
|  3 |                                    | 管道                   |                       | 水务及环境  | 固废处理                | 企业及               |                        |                         |
|  4 |                                    | 燃气业务               | 啤酒业务               | 业务       | 业务                    | 其他业务             | 分部间撇销             | 综合                    |
|  5 |                                    | 千港元                 | 千港元                 | 千港元     | 千港元                  | 千港元               | 千港元                 | 千港元                  |
|  6 | 分部收入（附注5)销售成本             | (52,462,793)58,094,041 | 12,841,809(8,542,920) |            | 二（7,148,003)9,499,601 |                      |                        | -(68,153,716)80,435,451 |
|  7 | 毛利                               | 5631248                | 4298889               |            | 2351598                 |                      |                        | -12281735               |
|  8 | 净利                               | 902511                 | 1002482               |            | 320125                  |                      |                        | -13958942               |
|  9 |                                    |                        |                       |            |                         |                     |                         |                         |
| 10 | 经营分部资料-续表                   |                        |                       |            |                         |                      | 序号                   | 2                       |
| 11 | 经营业务溢利财务费用                | 3139365                | 582826                |            | 1703731                 | (1,225,950)1,551,692 |                        | 二（1,646,388)6,977,614 |
| 12 | 分占下列公司溢利及亏损：合营企业     | (195,014)(10,081)      | -25784                |            | -199640                 | -1225950             |                        | 二（1,646,388)(10,081)  |
| 13 | 联营公司                           | 4583069                | 25989                 | 1720336    | -16852                  |                      |                        | 6312542                 |
| 14 | 税前溢利                           | 7517339                | 583031                | 1720336    | 1487239                 | 325742               | -                      | 11633687                |
| 15 |                                    |                        |                       |            |                         |                      | 北京控股有限公司       | 113                     |
| 16 |                                    |                        |                       |            |                         |                      | 2021年年报             |                         |
"""
    example_assistant2 = """
{
    "table_title": "经营分部报表",
    "table_extra_info": [
        ["时间", "二零二一年十二月三十一日", -1, -1, 1, 1, "core"],
        ["公司", "北京控股有限公司", -1, -1, 12, 7, "core"],
        ["文档类型", "2021年年报", -1, -1, 13, 7, "core"]
    ],
    "subtables": [
        {
            "table_title": "经营分部资料",
            "table_extra_info": [],
            "header_rows": [3, 4, 5],
            "data_area": [6, 8, 1, 8]
        },
        {
            "table_title": "经营分部资料-续表",
            "table_extra_info": [
                ["序号", "2", 9, 7, 9, 8, "auxiliary"]
            ],
            "header_rows": [3, 4, 5],
            "data_area": [11, 14, 1, 8]
        }
    ]
}
"""
    data_list = []
    for df_string in df_strings:
        history = [construct_user(example_user), construct_assistant(example_assistant), construct_user(example_user2), construct_assistant(example_assistant2), construct_user(df_string)]
        if extra_instruction_for_table_parsing != "":
            history.append(construct_user(extra_instruction_for_table_parsing))
        data_list.append((prompt, history))
    
    # gpt_responses = []
    # for start_index in range(0, len(data_list), 4):
    #     end_index = min(len(data_list), start_index+4)
    #     gpt_responses.extend(gpt4s_bulk(data_list[start_index:end_index], parallel=True, temperature=0, top_p=0.1, response_format={ "type": "json_object" }))

    # gpt_responses = gpt4s_bulk(data_list, parallel=global_parallel, model="gpt-4-turbo", temperature=0, top_p=0.1, response_format={ "type": "json_object" })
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

    prompt = """你是一个拥有优秀语义理解能力的实体提取AI，请从Excel文件的标题中提取可能包含的实体（entity）（非文档、表格等概念）和类型（label），以json形式返回，如：{{"entity":"高一二班", "label":"班级"}}
以下是一些预定义的实体类型和数据库中已有的实体类型，可从中挑选，也可以新建一个类型：
{}
{}
如果标题中不存在这样的实体，请用原标题作为实体，"_"作为实体类型。
    """.format(predefined_labels, ontology)
    res = gpt4_api(prompt, [construct_user(table_title)], response_format={ "type": "json_object" })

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
def get_table_from_quick(file_path, sheet_name, df, df_origin, table_json_quick, table_entity, table_entity_label, local_path, all_nodes_data, database_name):
    print("get_table_from_quick: " + str(file_path) + " " + sheet_name)
    # 分表只是表格划分，不单独作为实体

    start_time = time.time()

    results = []
    all_keys = []

    main_table_title = os.path.split(file_path)[-1]
    print(main_table_title)

    table_extra_info = table_json_quick["table_extra_info"]
    table_extra_info_all = [item for item in table_extra_info]


     # 表格name去重，目前不去重，会合并
    # if table_entity != None:

    #     table_origin_name = table_entity

    #     data_dict = {item[0]:item[1] for item in table_extra_info}
    #     data_dict["label"] = table_entity_label

    #     # entity name去重
    #     nodes = all_nodes_data[table_origin_name] if table_origin_name in all_nodes_data else []
    #     # print("重名节点：" + str(nodes))
    #     merged = False
    #     for node in nodes:
    #         # 匹配是同一个实体则合并
    #         if should_merge(node, data_dict):
    #             merged = True
    #             print("与节点合并: "+ str(node))
    #             table_entity = node["unique_name"]
    #             break

    #     if not merged and len(nodes) > 0:
    #         # 如果已有重名但都不匹配
    #         old_numbers = []
    #         for node in nodes:
    #             match = re.search(r'(_\d+)$', node['unique_name'])
    #             if match:
    #                 #underscore_number = 
    #                 old_numbers.append(int(match.group(1).lstrip('_')))
            
    #         # 从1开始，old_numbers里缺少的最小值
    #         new_number = 0
    #         while new_number in old_numbers:
    #             new_number += 1
        
    #         table_entity += f'_{new_number}'
    #     else:
    #         table_entity += '_0'
    #     # print("entity new_name: "+ entity)

    # TODO 把表格全局信息存到数据库
    table_info_saved = table_json_quick.copy()

    # 分表，实体数据
    all_entity = []
    all_entity_with_format = []
    subtables = table_json_quick["subtables"]
    for subtable in subtables:
        subtable_title = subtable["table_title"]
        subtable_extra_info = subtable["table_extra_info"]
        table_extra_info_all.extend(subtable_extra_info)

        if "data_area" not in subtable:
            print("未找到data_area")
            continue

        if subtable["data_area"] == None:
            print("data_area is None")
            continue
        print(subtable["data_area"])
        start_row, end_row, start_col, end_col = subtable["data_area"] # 1-indexed
        header_rows = subtable["header_rows"]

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
        # header = [" ".join([str(header[i]) for header in headers]) for i in range(len(headers[0]))]
        # 每列的header为列表
        header = [[str(header[i]) for header in headers] for i in range(len(headers[0]))]
        # header = [str(i) for i in header]
        print(header)

        # 用gpt重新判断实体在哪一列
        data_cols = []
        for col in range(start_col-1, end_col):
            col_data = df.iloc[start_row-1:end_row, col].tolist()
            data_cols.append(col_data)
        gpt_row_entity_col = get_entity_pos_algo([" ".join(item) for item in header], data_cols)
        if gpt_row_entity_col != None:
            row_entity_col = gpt_row_entity_col
        else:
            row_entity_col = 0


        for sutable_info in table_info_saved["subtables"]:
            if sutable_info["table_title"] == subtable_title:
                sutable_info["entity_col"] = row_entity_col + start_col # gloabl, 1-indexed
                break

        # 遍历子表格的每一行
        entities_with_format = []
        for row in range(start_row, end_row+1):
            if row in header_rows:
                continue
            row_data = df.iloc[row-1, start_col-1:end_col].tolist()
            row_data_with_format = df_origin.iloc[row-1, start_col-1:end_col].tolist()

            # 过滤所有行都是空的情况
            if all(item is None or item == "" for item in row_data):
                continue

            entity = str(row_data[row_entity_col])
            entity_with_format = str(row_data_with_format[row_entity_col])
            entities_with_format.append(entity_with_format)
            # print(f"entity: {str(entity)} type: {str(header[row_entity_col])}")
            origin_name = entity

            # data_dict = dict(zip(header, row_data))
            ''' 图数据库相关逻辑
            # --- entity name去重
            # 查询重名节点
            nodes = all_nodes_data[origin_name] if origin_name in all_nodes_data else []
            if len(nodes) > 0:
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
            # --- entity name去重
 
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
            '''

            # # 构建结果字典
            # result = {
            #     "src": {"src_file_name": os.path.basename(file_path), "src_file_path": local_path, "src_page": sheet_name, "src_row": row},
            #     "para": data_dict,
            #     "nodes": nodes,
            #     "properties": properties,
            #     "relations": relations
            # }
            # # print(json.dumps(result, indent=4, ensure_ascii=False))
            # results.append(result)

            # 构建kv tree
            # 所有v
            for col_i in range(len(header)):
                col_origin_index = col_i + start_col # 注意，从1开始编号，和excel一致
                if col_i == row_entity_col:
                    continue

                table_k = table_entity
                entity_k = origin_name
                header_k = header[col_i]
                v = row_data[col_i]
                # ks = [table_k, entity_k, header_k]

                # TODO 考虑空值是否要存
                if v == None or v == "" or v == "null":
                    continue

                # TODO 完善表格名实体提取
                keys = {
                    "表格名": table_k,
                    "行标题": entity_k,
                    "列标题": header_k[0],
                }
                for i in range(1, len(header_k)):
                    keys[f"列标题{i + 1}"] = header_k[i]

                attributes = {}

                for prop in subtable_extra_info + table_extra_info:
                    prop_k = prop[0]
                    prop_v = prop[1]
                    prop_type = prop[-1]
                    if prop_v != None and prop_v != "" and prop_v != "null": # 有值的属性才加入
                        if prop_type == "core":
                            keys[prop_k] = prop_v
                        else:  # default: auxiliary
                            attributes[prop_k] = prop_v
                        # print(prop_k, prop_v)
                # print(ks, v)

                # all_keys.extend(ks)
                all_keys.extend(keys.values())
            
                # ks.append(v)
                para = {
                    "keys": keys,
                    "attributes": attributes,
                    "value": v,
                }


                # 构建结果字典
                result = {
                    "src": {"src_file_name": os.path.basename(file_path), "src_file_path": local_path, "src_page": sheet_name, "src_row": row, "src_col": col_origin_index},
                    "subtable_title": subtable_title, # 用于标记分表，但不是ground truth
                    "para": para,
                    # "nodes": [],
                    # "properties": [],
                    # "formulas": [],
                    # "relations": [],
                    # "trends": [],
                }
                # print(json.dumps(result, indent=4, ensure_ascii=False))
                results.append(result)


            # 记录entity
            # all_entity.extend(nodes)
        
        all_entity_with_format.append(entities_with_format)

    # # 表格属性
    # # todo: 注意这里加了sheet_num次表格的实体，都是一样的，之后可能会改
    # if table_entity != None:
    #     nodes = [[table_entity, "rdf:type", table_entity_label]]
    #     properties = []
    #     relations = []

    #     for item in table_extra_info_all:
    #         if len(item) == 6:
    #             key, value, key_row, key_col, value_row, value_col = item
    #             properties.append([table_entity, key, value])
        
    #     properties.append([table_entity, "name", table_origin_name])

    #     for entity in all_entity:
    #         entity_name, rdf_type, type = entity
    #         relations.append([table_entity, type, entity_name])
    

        # results.append({
        #     "src": {"src_file_name": os.path.basename(file_path), "src_file_path": local_path, "src_page": sheet_name, "src_row": 0},
        #     "para": None,
        #     "nodes": nodes,
        #     "properties": properties,
        #     "relations": relations
        # })

    sheet_info = [table_info_saved, sheet_name, os.path.basename(file_path)]
    start_time = log_step_time(start_time, "parse results in get_table_from_quick")
    
    # grounding
    all_keys = list(set(all_keys))
    if '' in all_keys:
        all_keys.remove('')
    print("all keys in table:", all_keys)
    groundings = grounding(all_keys, database_name)
    for item in results:
        # for i in range(len(item["para"])-1):
        #     item["para"][i] = groundings[item["para"][i]]
        for k, v in item["para"]["keys"].items():
            if v in groundings.keys():
                item["para"]["keys"][k] = groundings[v]

    start_time = log_step_time(start_time, "grounding in get_table_from_quick")

    # 得到公式
    formulas_with_src = []
    all_formula_strings = []
    for entities_in_one_subtable in all_entity_with_format:
        print("!!!!!!!!!! entities_in_one_subtable: ", entities_in_one_subtable)
        prompt = """
这是一个表格中的实体名称列表。请根据实体名称前的缩进，结合通用常识，给出可发现的、重要的实体间计算关系，以形式化的公式表示，计算结果在等号左边，如"D"="A"+"B"+"C"。每个实体名称用英文引号包起来，注意去掉实体名称内部原本的英文引号。
按照每行一个公式输出，以换行符间隔，不要输出序号或其它额外内容。
如果无法发现明显的公式，直接返回空白即可。输出尽量简短。
"""
        res = gpt4_api(prompt, [construct_user(str(entities_in_one_subtable))])
        formula_strings = res.split('\n') if res is not None else []
        print(formula_strings)
        all_formula_strings.extend(formula_strings)
    all_formula_strings = list(filter(lambda x: x != '', all_formula_strings))
    # all_formula_strings = ['"其他收益"="投资收益（损失以“－”号填列）"+"汇兑收益"+"净敞口套期收益"+"公允价值变动收益"+"信用减值损失"+"资产减值损失"+"资产处置收益（损失以"-”号填列）"']
    # 公式grounding
    all_keys = []
    for formula_string in all_formula_strings:
        keys = re.findall(r'"([^"]+)"', formula_string)
        all_keys.extend(keys)
    print(all_keys)
    groundings = grounding(list(set(all_keys)), database_name) if len(all_keys) > 0 else {}

    for formula_string in all_formula_strings:
        keys = re.findall(r'"([^"]+)"', formula_string)
        for key in keys:
            val = groundings.get(key)
            if val is not None:  
                # formula_string = re.sub(f'"{key}"', f'"{val}"', formula_string) # 不必用正则
                formula_string = formula_string.replace(f'"{key}"', f'"{val}"')
        formula = Formula(formula_string)
        if formula.ast != None:
            formulas_with_src.append([
                formula, 
                {"src_file_name": os.path.basename(file_path), "src_file_path": local_path, "src_page": sheet_name, "src_row": -1, "src_col": -1}
            ])

    # 再次遍历 results，添加关系
    # for item in results:
    #     value_tuple = item["para"]
    #     formulas, trends = get_relations(value_tuple, all_formulas)
    #     item["formulas"] = formulas
    #     # item["dependencies"] = dependencies
    #     item["trends"] = trends
    print(formulas_with_src)
    start_time = log_step_time(start_time, "get formulas in get_table_from_quick")
    return results, formulas_with_src, sheet_info


if __name__ == "__main__":

    # file_path = "./files/发货联系单.xlsx"
    file_path = "./files/LS六月报表.xlsx"
    # file_path = "./files/高一二班学生信息统计表.xlsx"
    # file_path = "./files/LS财务信息搜集表.xlsx"
    # file_path = "./files/YKY财务信息搜集表_short.xlsx"
    # file_path = "./files/LS财务信息搜集表_short.xlsx"
    # file_path = "./files/北京控股有限公司2022年年度报告-部分.xlsx"
    # file_path = "./files/原始报表.xlsx"
    # file_path = "./files/北京控股有限公司2021年度经审计的合并财务报告_115-121.xlsx"
    # file_path = "./files/LS公司五月报表.xlsx"

#     if(os.path.splitext(file_path)[1] == '.xls'):
#         convert_xls_to_xlsx(file_path)
#         os.remove(file_path)
#         file_path +='x'

#     json_path = file_path.replace(".xlsx", ".json")
#     res = process_excel(file_path, "unknown")
#     with open(json_path, 'w', encoding='utf-8') as f:
#         json.dump(res, f, ensure_ascii=False, indent=4)
    
    # file_list = ["./files/LS.xlsx", "./files/YKY.xlsx"]
    # file_list = ["./files/LS六月报表.xlsx", "./files/YKY五月报表.xlsx"]
    file_list = ["./files/项目代发明细202304-1.xlsx"]
    database_name = "salary10"
    


    for file_path in file_list:

        if(os.path.splitext(file_path)[1] == '.xls'):
            convert_xls_to_xlsx(file_path)
            os.remove(file_path)
            file_path +='x'

        json_path = file_path.replace(".xlsx", ".json")
        formula_path = file_path.replace(".xlsx", "_formula.json")
        all_sheets_data, all_formulas_with_src, all_sheets_info = process_excel(file_path, "unknown", database_name, use_old_quick=False)


        # database_name = "test"
        # === grounding === 为了得到正确的relation，把grounding提前到 process_excel 内
        # keys = set()
        # for item in res:
        #     keys.update(item["para"][:-1])
        # keys = list(keys)
        # print(keys)
        # to_log_file(keys)

        # groundings = grounding(keys, database_name)
        # # 使用grounding结果，替换res中的key
        # for item in res:
        #     for i in range(len(item["para"])-1):
        #         item["para"][i] = groundings[item["para"][i]]
        # === grounding ends ===

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(all_sheets_data, f, ensure_ascii=False, indent=4)
        with open(formula_path, 'w', encoding='utf-8') as f:
            json.dump([[f.get_str(),src] for f, src in all_formulas_with_src], f, ensure_ascii=False, indent=4)
        print(all_sheets_info)
