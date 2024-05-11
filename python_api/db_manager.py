# -*- coding: utf-8 -*-
import json
import os
from utils import *
from formula import Formula

db_folder = "./db/"
file_folder = "./files/"

if not os.path.exists(db_folder):
    os.mkdir(db_folder)

if not os.path.exists(file_folder):
    os.mkdir(file_folder)

# 用文件模拟数据库
class DBManager:
    _data = []
    _tables = {}
    _formulas = []

    @staticmethod
    def get_db_paths(database_name):
        db_path = os.path.join(db_folder, database_name + "_db.json")
        table_file_path = os.path.join(db_folder, database_name + "_db_tables.json")
        db_formula_path = os.path.join(db_folder, database_name + "_db_formulas.json")
        return db_path, table_file_path, db_formula_path

    @staticmethod
    def load(database_name):
        print("DBManager, loading ", database_name)
        db_path, table_file_path, db_formula_path = DBManager.get_db_paths(database_name)

        try:
            with open(db_path, 'r', encoding='utf-8') as file:
                DBManager._data = json.load(file)
            with open(table_file_path, 'r', encoding='utf-8') as file:
                DBManager._tables = json.load(file)
            with open(db_formula_path, 'r', encoding='utf-8') as file:
                DBManager._formulas = json.load(file)
        except FileNotFoundError:
            # DBManager._data = []
            # DBManager.save(database_name)
            DBManager.clear(database_name) # 保证新建数据库时逻辑正确
        
        print(db_path, " loaded")

    @staticmethod
    def save(database_name):
        db_path, table_file_path, db_formula_path = DBManager.get_db_paths(database_name)

        with open(db_path, 'w', encoding='utf-8') as file:
            json.dump(DBManager._data, file, ensure_ascii=False, indent=4)
        with open(table_file_path, 'w', encoding='utf-8') as file:
            json.dump(DBManager._tables, file, ensure_ascii=False, indent=4)
        with open(db_formula_path, 'w', encoding='utf-8') as file:
            json.dump(DBManager._formulas, file, ensure_ascii=False, indent=4)
    
    @staticmethod
    def drop(database_name):
        # 删除3个json文件
        db_paths = DBManager.get_db_paths(database_name)
        for path in db_paths:
            if os.path.exists(path):
                os.remove(path)

    @staticmethod
    def clear(database_name):
        DBManager._data = []
        DBManager._tables = {}
        DBManager._formulas = []
        DBManager.save(database_name)

    @staticmethod
    def get_data(database_name):
        DBManager.load(database_name)
        return DBManager._data

    @staticmethod
    def get_all_file_list(database_name):
        DBManager.load(database_name)
        return list(DBManager._tables.keys())
    
    @staticmethod
    def get_unique_str(item):
        if "src" in item:
            return "_".join([str(i) for i in item["src"].values()])
        elif "para" in item:
            return "_".join([str(i) for i in item["para"]["keys"].values()])
        return ""

    @staticmethod
    def update(res: list, database_name):
        DBManager.load(database_name)
        # 重复的不要创建新id
        cur_id = len(DBManager._data)
        data_dict = {DBManager.get_unique_str(item["content"]): item for item in DBManager._data}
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

        DBManager._data = list(data_dict.values())
        # db.extend([{'id': db_index_base + i, 'content': item} for i, item in enumerate(res)])
        DBManager.save(database_name)
        return need_embedding_update

    # TODO:这个函数是否可以删掉
    @staticmethod
    def update_and_save(res: list, database_name):
        DBManager.load(database_name)
        DBManager.update(res, database_name)
        DBManager.save(database_name)

    @staticmethod
    def get_all_data_by_filename(file_name, database_name):
        DBManager.load(database_name)

        if len(file_name.split(".")) == 1: # 如果没有后缀
            file_name += ".xlsx" # 默认后缀为xlsx

        res = {}
        for data in DBManager._data:
            if data["content"]["src"]["src_file_name"] == file_name:

                # 添加关系
                from get_relation import get_relations
                value_tuple = data['content']["para"]
                formulas, trends = get_relations(value_tuple, [Formula(existing['formula_str']) for existing in DBManager._formulas], database_name)
                data['content']["formulas"] = formulas
                data['content']["trends"] = trends

                res.setdefault(data["content"]["subtable_title"], []).append(data)
        # res = [data for data in DBManager._data if data["content"]["src"]["src_file_name"] == file_name]
        res = [{"subtable_title": key, "data": value} for key, value in res.items()]
        return res
    
    def get_table_data_by_filename(file_name, database_name):
        DBManager.load(database_name)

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
    def get_data_by_id(id, database_name):
        DBManager.load(database_name)

        for data in DBManager._data:
            if data["id"] == int(id):

                # 添加关系
                from get_relation import get_relations
                value_tuple = data['content']["para"]
                formulas, trends = get_relations(value_tuple, [Formula(existing['formula_str']) for existing in DBManager._formulas], database_name)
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
        for data in DBManager._data:
            involved_keys = ["src_file_name", "src_page", "src_row", "src_col"]
            data_src = data["content"]["src"]
            # 要先检查src是否有这些key
            if all(key in src and data_src[key] == src[key] for key in involved_keys):

                # 添加关系
                from get_relation import get_relations
                value_tuple = data['content']["para"]
                formulas, trends = get_relations(value_tuple, [Formula(existing['formula_str']) for existing in DBManager._formulas], database_name)
                data['content']["formulas"] = formulas
                data['content']["trends"] = trends

                return data
        return None
    

# 以下维护表格整体数据
    @staticmethod
    def add_sheet_info(sheet_info, sheet_name, file_name, database_name):
        DBManager.load(database_name)
        DBManager._tables.setdefault(file_name, {})[sheet_name] = sheet_info
        DBManager.save(database_name)

    @staticmethod
    def add_table_info(table_info, file_name, database_name):
        DBManager.load(database_name)
        DBManager._tables[file_name] = table_info
        DBManager.save(database_name)

    @staticmethod
    def get_quick_data_by_filename(file_name, database_name):
        DBManager.load(database_name)
        # # 在 file_folder 下找到 "{file_name.split(".")[0]}_quick_{sheet_name}.json"形式的文件
        # # 返回文件内容
        # res = {}
        # for path in os.listdir(DBManager.file_folder):
        #     if path.startswith(file_name.split(".")[0] + "_quick_"):
        #         with open(DBManager.file_folder + path, 'r', encoding='utf-8') as file:
        #             sheet_name = path.split("_quick_")[1].split(".")[0]
        #             res[sheet_name] = json.load(file)
        # return res

        return DBManager._tables.get(file_name, {})

# 公式库
    @staticmethod
    def update_formulas(new_formulas_with_src, database_name):
        DBManager.load(database_name)
        
        base_idx = len(DBManager._formulas)

        for i, formula_with_src in enumerate(new_formulas_with_src):
            formula = formula_with_src[0]
            src = formula_with_src[1]
            is_duplicate = False
            for existing_formula in [Formula(existing['formula_str']) for existing in DBManager._formulas]:
                if formula.is_equivalent(existing_formula):
                    is_duplicate = True
                    break

            if not is_duplicate:
                DBManager._formulas.append({
                    'id': base_idx,
                    'formula_str': formula.get_str(),
                    'expression': formula.expression,
                    'src': src,
                })
                base_idx += 1

        DBManager.save(database_name)

    def get_formulas(database_name):
        DBManager.load(database_name)
        return DBManager._formulas


# DBManager.load() # 不要忘记加载数据


if __name__ == "__main__":
    import json
    from utils import *
    # print(DBManager.get_data())
    # data_str = json.dumps(DBManager.get_all_data_by_filename("LS"), ensure_ascii=False, indent=4)
    # to_log_file("db_test", "LS data\n" + data_str)
    # to_log_file("db_test", "\n\nid 100 data\n" + json.dumps(DBManager.get_data_by_id(100), ensure_ascii=False, indent=4))
    # data_str = json.dumps(DBManager.get_table_data_by_filename("LS"), ensure_ascii=False, indent=4)
    # to_log_file("db_test", "\n\nLS table\n" + data_str)

    data_str = json.dumps(DBManager.get_quick_data_by_filename("LS.xlsx"), ensure_ascii=False, indent=4)
    to_log_file("db_test", "\n\nLS quick\n" + data_str)

    
