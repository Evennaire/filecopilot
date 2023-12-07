import json




def get_schema_from_json(data):
    schema = {}
    schema["nodes"] = set()
    # 提取 data["nodes"] 中所有的 rdf:type
    for node in data["nodes"]:
        schema["nodes"].add(node[2])

    schema["nodes"] = list(schema["nodes"])

    schema["properties"] = {}
    for property in data["properties"]:
        node_type = [node[2] for node in data["nodes"] if node[0] == property[0]][0]
        property_name = property[1]
        schema["properties"].setdefault(node_type, set()).add(property_name)
    for node_type in schema["properties"].keys():
        schema["properties"][node_type] = list(schema["properties"][node_type])

    schema["relations"] = set()
    for relation in data["relations"]:
        node1_type = [node[2] for node in data["nodes"] if node[0] == relation[0]][0]
        relation_name = relation[1]
        node2_type = [node[2] for node in data["nodes"] if node[0] == relation[2]][0]
        schema["relations"].add(f"{node1_type}-[{relation_name}]->{node2_type}")
    schema["relations"] = list(schema["relations"])
    return schema


with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)
schema = get_schema_from_json(data)
# 保存 schema
with open("schema.json", "w", encoding="utf-8") as f:
    json.dump(schema, f, ensure_ascii=False, indent=4)