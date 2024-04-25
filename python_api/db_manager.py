# -*- coding: utf-8 -*-
import json
import os

# 用文件模拟数据库
class DBManager:
    db_path = "db.json"
    table_file_path = "db_tables.json"
    file_folder = "./files/"

    _data = []
    _tables = {}
    
    # @staticmethod
    def load():
        try:
            with open(DBManager.db_path, 'r', encoding='utf-8') as file:
                DBManager._data = json.load(file)
            with open(DBManager.table_file_path, 'r', encoding='utf-8') as file:
                DBManager._tables = json.load(file)
        except FileNotFoundError:
            # DBManager._data = []
            DBManager.save()

    @staticmethod
    def save():
        with open(DBManager.db_path, 'w', encoding='utf-8') as file:
            json.dump(DBManager._data, file, ensure_ascii=False, indent=4)
        with open(DBManager.table_file_path, 'w', encoding='utf-8') as file:
            json.dump(DBManager._tables, file, ensure_ascii=False, indent=4)

    @staticmethod
    def get_data():
        return DBManager._data
    
    @staticmethod
    def get_unique_str(item):
        if "src" in item:
            return "_".join([str(i) for i in item["src"].values()])
        elif "para" in item:
            return "_".join([str(i) for i in item["para"]["keys"].values()])
        return ""

    @staticmethod
    def update(res: list):
        # 重复的不要创建新id
        cur_id = len(DBManager._data)
        data_dict = {DBManager.get_unique_str(item["content"]): item for item in DBManager._data}

        for item in res:
            unique_str = DBManager.get_unique_str(item)
            if unique_str not in data_dict:
                data_dict[unique_str] = ({'id': cur_id, 'content': item})
                cur_id += 1
                # data_dict[unique_str] = item
            else:
                # 更新
                data_dict[unique_str]["content"] = item

        DBManager._data = list(data_dict.values())
        # db.extend([{'id': db_index_base + i, 'content': item} for i, item in enumerate(res)])
        # DBManager.save()

    @staticmethod
    def update_and_save(res: list):
        DBManager.update(res)
        DBManager.save()

    @staticmethod
    def get_all_data_by_filename(file_name):
        if len(file_name.split(".")) == 1: # 如果没有后缀
            file_name += ".xlsx" # 默认后缀为xlsx

        res = {}
        for data in DBManager._data:
            if data["content"]["src"]["src_file_name"] == file_name:
                res.setdefault(data["content"]["subtable_title"], []).append(data)
        # res = [data for data in DBManager._data if data["content"]["src"]["src_file_name"] == file_name]
        res = [{"subtable_title": key, "data": value} for key, value in res.items()]
        return res
    
    def get_table_data_by_filename(file_name):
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
    def get_data_by_id(id):
        for data in DBManager._data:
            if data["id"] == int(id):
                return data
        return None
    
    @staticmethod
    def get_data_by_src(src):
        if "src_file_name" in src and len(src["src_file_name"].split(".")) == 1: # 如果没有后缀
            src["src_file_name"] += ".xlsx" # 默认后缀为xlsx
        print(src)
        for data in DBManager._data:
            involved_keys = ["src_file_name", "src_page", "src_row", "src_col"]
            data_src = data["content"]["src"]
            # 要先检查src是否有这些key
            if all(key in src and data_src[key] == src[key] for key in involved_keys):
                return data
        return None
    

# 以下维护表格整体数据
    @staticmethod
    def add_sheet_info(sheet_info, sheet_name, file_name):
        DBManager._tables.setdefault(file_name, {})[sheet_name] = sheet_info
        DBManager.save()

    @staticmethod
    def add_table_info(table_info, file_name):
        DBManager._tables[file_name] = table_info
        DBManager.save()

    @staticmethod
    def get_quick_data_by_filename(file_name):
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


DBManager.load() # 不要忘记加载数据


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

    
