import os
import json


with open("高一二班学生信息统计表-5人.json", "r", encoding="utf-8") as f:
    raw = json.load(f)["Sheet1"]

data = {}

para_list = []
node_list = []
property_list = []
relation_list = []

node_list.append(("高一一班", "rdf:type", "班级"))
node_list.append(("高一二班", "rdf:type", "班级"))

node_list.append(("语文", "rdf:type", "科目"))
node_list.append(("数学", "rdf:type", "科目"))
node_list.append(("英语", "rdf:type", "科目"))

node_list.append(("张语文", "rdf:type", "教师"))
node_list.append(("李数学", "rdf:type", "教师"))
node_list.append(("王英语", "rdf:type", "教师"))
node_list.append(("吴英语", "rdf:type", "教师"))

property_list.append(("语文", "周课时", 5))
property_list.append(("数学", "周课时", 4))
property_list.append(("英语", "周课时", 3))

property_list.append(("张语文", "年龄", "41"))
property_list.append(("张语文", "性别", "女"))
property_list.append(("张语文", "电话", "REMOVED_SECRET901"))
property_list.append(("张语文", "学历", "本科"))
property_list.append(("李数学", "年龄", "55"))
property_list.append(("李数学", "性别", "男"))
property_list.append(("李数学", "电话", "REMOVED_SECRET912"))
property_list.append(("李数学", "学历", "大专"))
property_list.append(("王英语", "年龄", "44"))
property_list.append(("王英语", "性别", "男"))
property_list.append(("王英语", "电话", "11145678901"))
property_list.append(("王英语", "学历", "本科"))
property_list.append(("吴英语", "年龄", "30"))
property_list.append(("吴英语", "性别", "女"))
property_list.append(("吴英语", "电话", "REMOVED_SECRET900"))
property_list.append(("吴英语", "学历", "硕士"))
                    
relation_list.append(("高一一班", "班主任", "张语文"))
relation_list.append(("高一一班", "语文老师", "张语文"))
relation_list.append(("高一一班", "数学老师", "李数学"))
relation_list.append(("高一一班", "英语老师", "王英语"))
relation_list.append(("高一二班", "班主任", "吴英语"))
relation_list.append(("高一二班", "语文老师", "张语文"))
relation_list.append(("高一二班", "数学老师", "李数学"))
relation_list.append(("高一二班", "英语老师", "吴英语"))
relation_list.append(("张语文", "教授", "语文"))
relation_list.append(("李数学", "教授", "数学"))
relation_list.append(("王英语", "教授", "英语"))
relation_list.append(("吴英语", "教授", "英语"))

for idx, props in raw.items():
    # print(idx, props)
    node_list.append((props["学生姓名"], "rdf:type", "学生"))
    relation_list.append(("高一二班", "学生", props["学生姓名"]))
    for key, value in props.items():
        # para定义好奇怪，不管了
        if key != "学生姓名":
            property_list.append((props["学生姓名"], key, value))


data["file"] = {"name": "高一二班学生信息统计表-5人.xlsx", "path": ""}
data["para"] = para_list

data["nodes"] = node_list
data["properties"] = property_list
data["relations"] = relation_list


file_name = "data.json"
with open(file_name, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)