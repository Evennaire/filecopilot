# -*- coding: utf-8 -*-
import json
import os
import copy
from utils import *
from formula import Formula

db_folder = "./db/"
file_folder = "./files/"

if not os.path.exists(db_folder):
    os.mkdir(db_folder)

if not os.path.exists(file_folder):
    os.mkdir(file_folder)

ALL = "all"
DATA = "data"
TABLES = "tables"
FORMULAS = "formulas"
KEYS = "keys"
CHATS = "chats"
BEHAVIORS = "behaviors"

# TODO 最好改为可实例化的类，每个数据库都有一个全局DBManager对象，以在并发情况下更可靠
class DBManager:
    _data_default = {
        DATA: [],
        TABLES: {},
        FORMULAS: [],
        KEYS: {"standard": {}, "cur_index": 0},
        CHATS: [],
        BEHAVIORS: []
    }
    _data = copy.deepcopy(_data_default)

    @staticmethod
    def get_db_path(database_name, db_type):
        db_suffixes = {
            DATA: "_db.json",
            TABLES: "_db_tables.json",
            FORMULAS: "_db_formulas.json",
            KEYS: "_db_keys.json",
            CHATS: "_db_chats.json",
            BEHAVIORS: "_db_behaviors.json"
        }
        return os.path.join(db_folder, database_name + db_suffixes[db_type])

    @staticmethod
    def load(database_name, db_type=ALL):
        if db_type == ALL:
            for type in [DATA, TABLES, FORMULAS, KEYS]:
                DBManager.load(database_name, type)
            print("DBManager, loaded", database_name)
        else:
            print("DBManager, loading", database_name, db_type)
            db_path = DBManager.get_db_path(database_name, db_type)
            try:
                with open(db_path, 'r', encoding='utf-8') as file:
                    DBManager._data[db_type] = json.load(file)
            except FileNotFoundError:
                DBManager.clear(database_name, db_type) # 保证新建数据库时逻辑正确

    @staticmethod
    def save(database_name, db_type=ALL):
        if db_type == ALL:
            for type in [DATA, TABLES, FORMULAS, KEYS]:
                DBManager.save(database_name, type)
        else:
            db_path = DBManager.get_db_path(database_name, db_type)
            with open(db_path, 'w', encoding='utf-8') as file:
                json.dump(DBManager._data[db_type], file, ensure_ascii=False, indent=4)
    
    @staticmethod
    def drop(database_name):
        for db_type in [DATA, TABLES, FORMULAS, KEYS]:
            path = DBManager.get_db_path(database_name, db_type)
            if os.path.exists(path):
                os.remove(path)

    @staticmethod
    def clear(database_name, db_type=ALL):
        if db_type == ALL:
            DBManager._data = copy.deepcopy(DBManager._data_default)
            DBManager.save(database_name)
        else:
            print("DBManager, clearing", database_name, db_type)
            DBManager._data[db_type] = copy.deepcopy(DBManager._data_default[db_type])
            print(DBManager._data_default[db_type])
            DBManager.save(database_name, db_type)

    @staticmethod
    def get_data(database_name):
        DBManager.load(database_name, DATA)
        return DBManager._data[DATA]

    @staticmethod
    def get_all_file_list(database_name):
        DBManager.load(database_name, TABLES)
        return list(DBManager._data[TABLES].keys())
    
    @staticmethod
    def get_unique_str(item):
        # # if "src" in item:
        # #     return "_".join([str(i) for i in item["src"].values()])
        # # el
        # if "para" in item:
        #     return "_".join([str(i) for i in item["para"]["keys"].values()]) if isinstance(item['para'], dict) else item['para']
        # 优先用src作为唯一标识，因为para可能会有重复
        if "src" in item:
            return "_".join([str(i) for i in item["src"].values()])
        elif "para" in item:
            if "keys" in item["para"]:
                return "_".join([str(i) for i in item["para"]["keys"].values()])
            else:
                return str(item["para"])
        return ""

    @staticmethod
    def update(res: list, database_name):
        DBManager.load(database_name, DATA)
        # 重复的不要创建新id
        cur_id = len(DBManager._data[DATA])
        data_dict = {DBManager.get_unique_str(item["content"]): item for item in DBManager._data[DATA]}
        need_embedding_update = []

        for item in res:
            unique_str = DBManager.get_unique_str(item)
            if unique_str not in data_dict:
                data_dict[unique_str] = ({'id': cur_id, 'content': item})
                need_embedding_update.append({'id': cur_id, 'content': item})
                cur_id += 1
                # data_dict[unique_str] = item
            else:
                # 更新
                data_dict[unique_str]["content"] = item
                need_embedding_update.append(data_dict[unique_str])

        DBManager._data[DATA] = list(data_dict.values())
        # db.extend([{'id': db_index_base + i, 'content': item} for i, item in enumerate(res)])
        DBManager.save(database_name, DATA)
        return need_embedding_update

    @staticmethod
    def get_all_data_by_filename(file_name, database_name):
        DBManager.load(database_name, DATA)

        if len(file_name.split(".")) == 1: # 如果没有后缀
            file_name += ".xlsx" # 默认后缀为xlsx

        res = {}
        for data in DBManager._data[DATA]:
            if data["content"]["src"]["src_file_name"] == file_name:

                # 添加关系
                from get_relation import get_relations
                target_content = data['content']
                formulas, trends = get_relations(target_content, [Formula(existing['formula_str'], existing['src']) for existing in DBManager._data[FORMULAS]], database_name)
                data['content']["formulas"] = formulas
                data['content']["trends"] = trends

                res.setdefault(data["content"]["subtable_title"], []).append(data)
        # res = [data for data in DBManager._data[DATA] if data["content"]["src"]["src_file_name"] == file_name]
        res = [{"subtable_title": key, "data": value} for key, value in res.items()]
        return res
    
    def get_table_data_by_filename(file_name, database_name):
        all_data = DBManager.get_all_data_by_filename(file_name)
        # 按照src_row和src_col排序
        res = []
        for subtable in all_data:
            rows = {}
            for item in subtable["data"]:
                rows.setdefault(item["content"]["src"]["src_row"], []).append(item)
            rows = sorted(rows.items(), key=lambda x: x[0])
            rows = [x[1] for x in rows]
            # simplified_rows = {}
            # ids = {}

            # # ["para"][1] 是 entity，["para"][2] 是 header
            # for row in rows:
            #     row.sort(key=lambda x: x["content"]["src"]["src_col"])
            #     # 格式： {"entity": {"header1": value1, "header2": value2}}
            #     entity_name = row[0]["content"]["para"][1]
            #     simplified_rows[entity_name] = {item["content"]["para"][2]: item["content"]["para"][-1] for item in row}
            #     ids[entity_name] = [item["id"] for item in row]
            
            # res.append({"subtable_title": subtable["subtable_title"], "data": simplified_rows, "ids": ids})

            simplified_rows = []
            # headers = [item["content"]["para"][2] for item in rows[0]]
            headers = [item["content"]["para"]["keys"]["列标题"] for item in rows[0]]
            
            # ["para"][1] 是 entity，["para"][2] 是 header
            for row in rows:
                row.sort(key=lambda x: x["content"]["src"]["src_col"])
                # 格式： {"entity": {"header1": value1, "header2": value2, ...}}
                # entity_name = row[0]["content"]["para"][1]
                entity_name = row[0]["content"]["para"]["keys"]["行标题"]
                simplified_row = {
                    "row_label": entity_name,
                    # "row_data": [item["content"]["para"][-1] for item in row],
                    "row_data": [item["content"]["para"]["value"] for item in row],
                    "row_ids": [item["id"] for item in row]
                }
                simplified_rows.append(simplified_row)
            
            res.append({"subtable_title": subtable["subtable_title"], "headers": headers, "data": simplified_rows})
        return res
    
    @staticmethod
    def get_data_by_id(id, database_name, reload=True):
        if reload:
            DBManager.load(database_name)

        for data in DBManager._data[DATA]:
            if data["id"] == int(id):

                # 添加关系
                from get_relation import get_relations
                target_content = data['content']
                if isinstance(target_content['para'], dict): # 表格数据
                    formulas, trends = get_relations(target_content, [Formula(existing['formula_str'], existing['src']) for existing in DBManager._data[FORMULAS]], database_name)
                else:
                    formulas, trends = [], []
                data['content']["formulas"] = formulas
                data['content']["trends"] = trends

                return data
        return None
    
    @staticmethod
    def get_data_by_src(src, database_name):
        DBManager.load(database_name)

        if "src_file_name" in src and len(src["src_file_name"].split(".")) == 1: # 如果没有后缀
            src["src_file_name"] += ".xlsx" # 默认后缀为xlsx
        print(src)
        for data in DBManager._data[DATA]:
            involved_keys = ["src_file_name", "src_page", "src_row", "src_col"]
            data_src = data["content"]["src"]
            # 要先检查src是否有这些key
            if all(key in src and data_src[key] == src[key] for key in involved_keys):

                # 添加关系
                from get_relation import get_relations
                target_content = data['content']
                formulas, trends = get_relations(target_content, [Formula(existing['formula_str'], existing['src']) for existing in DBManager._data[FORMULAS]], database_name)
                data['content']["formulas"] = formulas
                data['content']["trends"] = trends

                return data
        return None
    

    # ================== TABLES ==================
    @staticmethod
    def add_sheet_info(sheet_info, sheet_name, file_name, database_name):
        DBManager.load(database_name, TABLES)
        DBManager._data[TABLES].setdefault(file_name, {})[sheet_name] = sheet_info
        DBManager.save(database_name, TABLES)

    @staticmethod
    def add_table_info(table_info, file_name, database_name):
        DBManager.load(database_name, TABLES)
        DBManager._data[TABLES][file_name] = table_info
        DBManager.save(database_name, TABLES)

    @staticmethod
    def get_quick_data_by_filename(file_name, database_name):
        DBManager.load(database_name, TABLES)
        return DBManager._data[TABLES].get(file_name, {})

    # ================== FORMULAS ==================
    @staticmethod
    def update_formulas(new_formulas_with_src, database_name):
        DBManager.load(database_name, FORMULAS)
        
        base_idx = len(DBManager._data[FORMULAS])

        for i, formula_with_src in enumerate(new_formulas_with_src):
            formula = formula_with_src[0]
            src = formula_with_src[1]
            is_duplicate = False
            for existing_formula in [Formula(existing['formula_str'], existing['src']) for existing in DBManager._data[FORMULAS]]:
                if formula.is_equivalent(existing_formula):
                    is_duplicate = True
                    break

            if not is_duplicate:
                DBManager._data[FORMULAS].append({
                    'id': base_idx,
                    'formula_str': formula.get_str(),
                    'expression': formula.expression,
                    'src': src,
                })
                base_idx += 1

        DBManager.save(database_name, FORMULAS)

    def get_formulas(database_name):
        DBManager.load(database_name, FORMULAS)
        return DBManager._data[FORMULAS]
    
    # ================== KEYS ==================
    @staticmethod
    def get_standard_keys_dict(database_name):
        DBManager.load(database_name, KEYS)
        return DBManager._data[KEYS]["standard"]
    
    @staticmethod
    def get_standard_keys_list(database_name):
        DBManager.load(database_name, KEYS)
        return list(DBManager._data[KEYS]["standard"].values())
    
    @staticmethod
    def add_keys(database_name, keys: list):
        DBManager.load(database_name, KEYS)
        for i, key in enumerate(keys):
            # 检查是否已存在
            if key in DBManager._data[KEYS]["standard"].values():
                continue
            DBManager._data[KEYS]["standard"][str(DBManager._data[KEYS]["cur_index"] + i)] = key
        DBManager._data[KEYS]["cur_index"] += len(keys)
        DBManager.save(database_name, KEYS)

    @staticmethod
    def remove_repeated_keys(database_name):
        DBManager.load(database_name, KEYS)
        '''去除数据库中重复的key'''
        keys = list(DBManager._data[KEYS]["standard"].values())
        keys = list(set(keys))
        DBManager._data[KEYS]["standard"] = {str(i): key for i, key in enumerate(keys)}
        DBManager._data[KEYS]["cur_index"] = len(keys)
        DBManager.save(database_name, KEYS)

    # ================== CHATS ==================
    @staticmethod
    def add_chat_record(database_name, record):
        DBManager.load(database_name, CHATS)
        DBManager._data[CHATS].append(record)
        DBManager.save(database_name, CHATS)
    
    @staticmethod
    def add_chat_records(database_name, records):
        DBManager.load(database_name, CHATS)
        DBManager._data[CHATS].extend(records)
        DBManager.save(database_name, CHATS)
    
    @staticmethod
    def get_chat_history(database_name):
        DBManager.load(database_name, CHATS)
        print("get chat history:", len(DBManager._data[CHATS]), "records")
        return DBManager._data[CHATS]
    
    @staticmethod
    def get_chat_history_by_roles(database_name, role_list):
        DBManager.load(database_name, CHATS)
        def extract_fields(data, fields):
            return {key: data[key] for key in fields if key in data}
        return [extract_fields(record, ["role", "content"]) for record in DBManager._data[CHATS] if record["role"] in role_list]
    
    @staticmethod
    def clear_chat_history(database_name):
        DBManager.clear(database_name, CHATS)

    # ================== BEHAVIORS ==================
    @staticmethod
    def add_behavior_record(database_name, record):
        DBManager.load(database_name, BEHAVIORS)
        DBManager._data[BEHAVIORS].append(record)
        DBManager.save(database_name, BEHAVIORS)

if __name__ == "__main__":
    import json
    from utils import *
    # print(DBManager.get_data())
    # data_str = json.dumps(DBManager.get_all_data_by_filename("LS"), ensure_ascii=False, indent=4)
    # to_log_file("LS data\n" + data_str)
    # to_log_file("\n\nid 100 data\n" + json.dumps(DBManager.get_data_by_id(100), ensure_ascii=False, indent=4))
    # data_str = json.dumps(DBManager.get_table_data_by_filename("LS"), ensure_ascii=False, indent=4)
    # to_log_file("\n\nLS table\n" + data_str)

    data_str = json.dumps(DBManager.get_quick_data_by_filename("LS.xlsx"), ensure_ascii=False, indent=4)
    to_log_file("\n\nLS quick\n" + data_str)

    
