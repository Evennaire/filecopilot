import copy
from collections import deque
import os

def find_deepest_dict_list_and_remove(obj):
    def recurse(item, depth=0, path=None):
        if path is None:
            path = []
        # 用于存储当前找到的最深字典列表和其深度
        nonlocal deepest_depth, deepest_lists, deepest_path
        if isinstance(item, dict):
            for key, value in item.items():
                # 递归遍历字典
                recurse(value, depth + 1, path + [key])
        elif isinstance(item, list) and all(isinstance(elem, dict) for elem in item):
            # 检查列表是否是最深的字典列表
            if depth >= deepest_depth:
                deepest_depth = depth
                deepest_lists = item
                deepest_path = path
    deepest_depth = 0
    deepest_lists = None
    deepest_path = []
    recurse(obj)
    modified_obj = copy.deepcopy(obj)

    # 从副本中删除最深的列表
    if deepest_path:
        # 获取到最深列表的父级字典
        parent = modified_obj
        for key in deepest_path[:-1]:
            parent = parent[key]
        # 从父级字典中删除最深的列表
        parent.pop(deepest_path[-1], None)
    return deepest_path[-1] if deepest_path else None, deepest_lists, modified_obj

def transform_product_info(product_list, product_type, sheet_name, full_path):
    """
    :param product_list: 包含产品信息的字典列表。
    :param product_type: 用于 'rdf:type' 的类型名称。
    :param file_name: 用于 'file' 部分和 'relations' 部分的文件名。
    :return: 转换后的数据列表。
    """
    transformed_data = []
    file_name = os.path.basename(full_path)  # 获取文件名和扩展名
    file_name = os.path.splitext(file_name)[0]  # 去除扩展名

    for product in product_list:
        first_key_value = next(iter(product.values()))

        transformed_product = {
            "file": { "name": file_name, "path": full_path},
            "para": {
                "filename": f"{file_name}-{sheet_name}",
                **product
            },
            "nodes": [
                [first_key_value, "rdf:type", product_type]
            ],
            "properties": [
                [first_key_value, key, value] for key, value in product.items()
            ],
            "relations": [
                [file_name, product_type, first_key_value]
            ]
        }

        transformed_data.append(transformed_product)
    return transformed_data

# def split_text_into_chunks(paragraphs, max_chunk_length=500):
#     """
#     基于段落合并划分成chunks。
#     :param paragraphs: 段落列表。
#     :param max_chunk_length: 每个chunk的最大字符数。
#     :return: 分割后的chunk列表。
#     """
#     chunks = []
#     current_chunk = ""

#     for paragraph in paragraphs:
#         # 检查当前段落是否会使chunk超过最大长度
#         if len(current_chunk) + len(paragraph) + 1 <= max_chunk_length:
#             current_chunk += paragraph + "\n"  # 添加段落并用空格分隔
#         else:
#             # 当前chunk已满，添加到chunks列表，并开始新的chunk
#             chunks.append(current_chunk.strip())
#             current_chunk = paragraph + " "

#     # 添加最后一个chunk（如果有）
#     if current_chunk:
#         chunks.append(current_chunk.strip())

#     return chunks

def transform_non_table_info(chunks, file_path, sheet_name, local_path):
    """
    :param chunks: 包含纯文本的string列表。
    :param file_name: 用于 'file' 部分和 'relations' 部分的文件名。
    :return: 转换后的数据列表。
    """
    transformed_data = []

    for idx, chunk in enumerate(chunks):
    # for idx, chunk in enumerate(split_text_into_chunks(paragraphs)): # 已经在read_word_document中处理
        # todo: 可能还要对paragraph作处理，比如提取summary

        transformed_product = {
            "src": { 
                "src_file_name": os.path.basename(file_path), 
                "src_file_path": local_path, 
                "src_chunk_idx": idx,
                # "src_page": 0,
                # "src_row": 0,
                # "src_col": 0,
            },
            "para": chunk,
            "nodes": [], # 提取不了实体的纯文本不存图数据库
            "properties": [],
            "relations": []
        }

        transformed_data.append(transformed_product)
    return transformed_data

def main_entity_json(full_path, json_data, sheet_name):
    file_name = os.path.basename(full_path)  # 获取文件名和扩展名
    file_name = os.path.splitext(file_name)[0]  # 去除扩展名
    """转化文件这一实体的json"""
    template = {
        "file": {"name": file_name, "path": full_path},
        "para": {"filename": f"{file_name}-{sheet_name}"},
        "nodes": [ 
            [file_name, "rdf:type", "表格名称"]
        ],
        "properties": [],
        "relations": []
    }

    def process_nested_json(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, dict):
                    # 如果值是字典，递归调用
                    process_nested_json(v)
                else:
                    # 如果值不是字典，那么这是最小的键值对
                    template["para"][k] = v
                    template["properties"].append([file_name, k, v])
        elif isinstance(obj, list):
            for item in obj:
                process_nested_json(item)
    process_nested_json(json_data)
    return template

def json_transform(data, full_path, sheet_name):
    # 查找最深的字典列表和对应的key
    deepest_key, deepest_lists, modified_data = find_deepest_dict_list_and_remove(data)
    # 检查 deepest_lists 是否为 None，即没有成员信息或者具体的商品信息
    if deepest_lists is None:
        raise ValueError("No suitable list found in JSON data")
    transformed = transform_product_info(deepest_lists, deepest_key, sheet_name, full_path)
    transformed.append(main_entity_json(full_path, modified_data, sheet_name))
    return transformed

def try_convert_int_float(value):
    """尝试将字符串转换为int或float。如果是None，则保持不变。"""
    if value is None:
        return value
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value

def convert_values_int_float(data):
    """使用迭代方法遍历和转换数据。"""
    queue = deque([(None, None, data)])
    while queue:
        parent, key, current = queue.pop()
        if isinstance(current, dict):
            null_cnt = 0
            for k, v in current.items():
                if k == None:
                    print(k, v)
                    k = "null-" + str(null_cnt)
                    null_cnt += 1

            for k, v in current.items():
                if isinstance(v, (dict, list)):
                    queue.append((current, k, v))
                else:
                    current[k] = try_convert_int_float(v)
        elif isinstance(current, list):
            for i in range(len(current)):
                if isinstance(current[i], (dict, list)):
                    queue.append((current, i, current[i]))
                else:
                    current[i] = try_convert_int_float(current[i])
