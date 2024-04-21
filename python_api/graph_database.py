from neo4j import GraphDatabase

from utils import *
import json
# from app import *

LOG_FILE = 'api.log'

def create_graph(content):
    # name是唯一的
    nodes = []              # list of ["张三", "rdf:type", "学生"]
    properties = []         # list of ["张三", "学号", "20210101"]
    relations = []          # list of ["高一三班", "学生", "张三"]
    name_to_label = {}      # dict of {"张三": "学生"}
    node_metadatas = {}     # dict of {"张三": {file:xx, path:xx, row:xx, ...}}

    def check_node(name):
        if name not in name_to_label:
            nodes = nodes + [[name, "rdf:type", "Default"]]
            name_to_label[name] = "Default"
            add_node("Default", name)

    for dataitem in content:
        nodes += dataitem["nodes"]
        properties += dataitem["properties"]
        relations += dataitem["relations"]

        # todo: 未处理一个数据项对应多个entity的情况
        for node in dataitem['nodes']:
            if node[0]:
                node_metadatas[node[0]] = dataitem['src']

    nodes = [node for node in nodes if node[0]]
    properties = [property for property in properties if property[0]]
    relations = [relation for relation in relations if relation[0] and relation[2]]

    properties_dict = {}
    for property in properties:
        entity, key, value = property
        if entity in properties_dict:
            properties_dict[entity][key] = value
        else:
            node_metadata = node_metadatas[entity] if entity in node_metadatas else {}
            properties_dict[entity] = {key: value, **node_metadata}

    print("Start creating graph...")
    # print("Nodes:\n", nodes)
    # print("Properties:\n", properties)
    # print("Relations:\n", relations)

    with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
        driver.verify_connectivity()

        for node in nodes:
            name_to_label[node[0]] = node[2]
            add_node_with_property(driver, node[2], node[0], properties_dict[node[0]])

        # for property in properties:
        #     check_node(property[0])
        #     add_property(driver, name_to_label[property[0]], property[0], property[1], property[2])

        for relation in relations:
            check_node(relation[0])
            check_node(relation[2])
            add_relation(driver, name_to_label[relation[0]], name_to_label[relation[2]], relation[0], relation[2], relation[1])

        # for node in nodes:
        #     add_property(driver, name_to_label[node[0]], node[0], "path", file_path)
    print("graph crated.")


def add_node(driver, label, name):
    try:
        print("Add node: ", label, name)
        
        summary = driver.execute_query(
            "MERGE (:`{label}` {{unique_name: '{name}'}})".format(label=label, name=name),
            database_="neo4j"
        ).summary
        print("Succesfully created {nodes_created} nodes in {time} ms.".format(
            nodes_created=summary.counters.nodes_created,
            time=summary.result_available_after
        ))

    except Exception as e:
        print("Failed to create node. " + str(e))
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)

def add_node_with_property(driver, label, name, props):
    try:
        print("Add node: ", label, name, props)
        
        summary = driver.execute_query(
            "MERGE (:`{label}` {{unique_name: '{name}', {props_string}}})".format(
                label=label, 
                name=name, 
                props_string=', '.join(f"`{key}`: '{value}'" for key, value in props.items())
            ),
            database_="neo4j"
        ).summary
        print("Succesfully created {nodes_created} nodes in {time} ms.".format(
            nodes_created=summary.counters.nodes_created,
            time=summary.result_available_after
        ))

    except Exception as e:
        print("Failed to create node. " + str(e))
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)

def add_property(driver, label, name, property, value):
    try:
        print("Add property: ", label, name, property, value)

        driver.execute_query(
            "MATCH (p:`{label}` {{unique_name: '{name}'}}) SET p.{property} = '{value}'".format(
                label=label,
                name=name,
                property="`"+property+"`",
                value=value
            ),
            database_="neo4j",
        )
        print("Successfully added property.")

    except Exception as e:
        print("Failed to add property.")
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)

def add_relation(driver, label_from, label_to, name_from, name_to, relation):
    try:
        print("Add relation: ", label_from, label_to, name_from, name_to, relation)
       
        driver.execute_query(
            "MATCH (p:`{label_from}` {{unique_name: '{name_from}'}}), \
            (q:`{label_to}` {{unique_name: '{name_to}'}}) \
            MERGE (p)-[:{relation}]->(q)".format(
                label_from=label_from,
                label_to=label_to,
                name_from=name_from,
                name_to=name_to,
                relation="`"+relation+"`"
            ),
            database_="neo4j"
        )
        print("Successfully added relationship.")
    except Exception as e:
        print("Failed to add relationship.")
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)


# 返回：origin_name为key，列表为value的node字典
def get_all_nodes_with_attributes():
    with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
        driver.verify_connectivity()
        records, summary, keys = driver.execute_query(
            "MATCH (n) RETURN n",
            database_="neo4j",
        )
        nodes_data = {}  # 使用字典，origin_name为key
        for record in records:
            if record['n'] is not None:  # 确保名称不是空的
                node_data = dict(record['n'])
                node_data["label"] = list(record['n'].labels)
                origin_name = node_data["name"] if "name" in node_data else "None"
                if origin_name in nodes_data:
                    nodes_data[origin_name].append(node_data)
                else:
                    nodes_data[origin_name] = [node_data]
        # Summary information  
        print("The query `{query}` returned {records_count} records in {time} ms.".format(
            query=summary.query, records_count=len(records),
            time=summary.result_available_after
        ))

        return nodes_data

# 得到节点所有属性和一跳关系节点信息
# entities_name: 节点name列表
# return: list of string 
def get_entities_info(entities_name):
    try:
        with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
            driver.verify_connectivity()

            all_nodes = {}
            relations_info = set()
            for name in entities_name:
                # 获取节点及其一跳关系的节点信息
                records, summary, keys = driver.execute_query(
                    "MATCH (related)-[r]->(n {{unique_name: '{name}'}}) "
                    "RETURN n, type(r) as relationType, related".format(name=name),
                    database_="neo4j",
                )
                for record in records:
                    # 添加节点到集合以确保唯一性
                    all_nodes[record["n"]['unique_name']] = dict(record["n"])#', '.join([f'{k}:{v}' for k, v in dict(record["n"]).items()])
                    all_nodes[record["related"]['unique_name']] = dict(record["related"])#', '.join([f'{k}:{v}' for k, v in dict(record["related"]).items()])
                    # 收集关系信息
                    relations_info.add(f"{record['related']['unique_name']}--{record['relationType']}-->{record['n']['unique_name']}")

            # relations_info = list(relations_info)
            relations_info = []
            # 提取所有独特节点的属性信息
            nodes_info = []
            srcs = []
            for k, v in all_nodes.items():
                origin_name = None
                src = {}
                if "name" in v:
                    origin_name = v['name']
                    del v["name"]
                if "path" in v:
                    del v["path"]
                if "unique_name" in v:
                    del v["unique_name"]

                if "src_file_name" in v:
                    src['src_file_name'] = v["src_file_name"]
                    del v["src_file_name"]
                else:
                    src['src_file_name'] = ""

                if "src_row" in v:
                    src['src_row'] = v["src_row"]
                    del v["src_row"]
                else:
                    src['src_row'] = ''

                if "src_page" in v:
                    src['src_page'] = v["src_page"]
                    del v["src_page"]
                else:
                    src['src_page'] = ''

                if "src_file_path" in v:
                    src['src_file_path'] = v["src_file_path"]
                    del v["src_file_path"]
                else:
                    src['src_file_path'] = ''

                nodes_info.append(f"'{origin_name}', properties: {v}")
                srcs.append(src)

            return [f"[{str(i)}] {str(info)}" for i, info in enumerate(nodes_info + relations_info)], srcs
        
    except Exception as e:
        print("Error occurred in get_entities_info: " + str(e))
        return []

def get_all_src_file_names():
    try:
        with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
            driver.verify_connectivity()

            src_file_names = set()  # Use a set to ensure uniqueness
            # Query to get the 'src_file_name' attribute from all nodes
            records, summary, keys = driver.execute_query(
                "MATCH (n) RETURN n.src_file_path as file_path",
                database_="neo4j",
            )
            for record in records:
                # Add 'src_file_name' to the set if it's not None
                if record['file_path'] is not None:
                    src_file_names.add(record['file_path'])

            return list(src_file_names)  # Convert the set to a list before returning
        
    except Exception as e:
        print("Error occurred in get_all_unique_src_file_names: " + str(e))
        return []

def get_ontology():
    with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
        try:
            driver.verify_connectivity()
        except:
            return {}
        records_entity, _, _ = driver.execute_query(
            """
            MATCH (n) 
            RETURN labels(n) as EntityType, keys(n) as Attributes
            """,
            database_="neo4j",
        )

        records_relation, _, _ = driver.execute_query(
            """
            MATCH (a)-[r]->(b)
            RETURN type(r) as RelationshipType, labels(a) as FromEntity, labels(b) as ToEntity
            """
        )

        records_name, _, _ = driver.execute_query(
            """
            MATCH (n)
            RETURN labels(n) as EntityType, n.name as Name
            """
        )
        

        entities = {}
        for record in records_entity:
            type = record["EntityType"][0]
            attributes = record["Attributes"]
            
            if type in entities:
                entities[type] = list(set(entities[type] + attributes)) # 去重
            else:
                entities[type] = attributes
        # print(entities)
        
        relations = []
        for record in records_relation:
            # type = record["RelationshipType"]
            # from_entity = record["FromEntity"][0]
            # to_entity = record["ToEntity"][0]

            # if [type, from_entity, to_entity] not in relations:
            #     relations.append([type, from_entity, to_entity])
            # 用spo的形式，语义上更清晰
            triple = {}
            triple["s"] = record["FromEntity"][0]
            triple["p"] = record["RelationshipType"]
            triple["o"] = record["ToEntity"][0]
            if triple not in relations:
                relations.append(triple)
        # print(relations)
                
        names = {}
        for record in records_name:
            type = record["EntityType"][0]
            name = record["Name"]
            if type in names:
                names[type].append(name)
            else:
                names[type] = [name]
        # 去重
        for key, value in names.items():
            names[key] = list(set(value))

        formatted_output = "- Entities:\n"
        for str in [f"{key}: Attributes include {', '.join(value)}" for key, value in entities.items()]:
            formatted_output += "   + " + str + "\n"
        
        formatted_output += "- Relationships:\n"

        for str in [f"{item['p']}: connects {item['s']}  to {item['o']} " for item in relations]:
            formatted_output += "   + " + str + "\n"

        # print(formatted_output)

        ontology = {"entities": list(entities.keys()), "properties": entities, "relationships": relations, "names": names}
        with open("ontology.json", 'w', encoding='utf-8') as f:
            json.dump(ontology, f, ensure_ascii=False, indent=4)
        return ontology

def exec_query(cypher_query):
    try:
        with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
            driver.verify_connectivity()
            records, summary, keys = driver.execute_query(
                cypher_query,
                database_="neo4j",
            )
            return records
    except Exception as e:
        print("exec cypher error: "+str(e))
        return None

def clear_graphdb():
    exec_query("MATCH (n) OPTIONAL MATCH (n)-[r]-() DELETE n,r")
    print("已删除所有数据")

if __name__ == "__main__":
    # with open(os.path.join(app.config['UPLOAD_FOLDER'], "LS.json"), 'r', encoding='utf-8') as f:
    #     content = json.load(f)
    json_contents = [
            {
            "src": {
                "src_file_name": "./files/河北省促进民间投资高质量发展若干措施的通知.docx",
                "src_file_path": "河北省促进民间投资高质量发展若干措施的通知.docx",
                "src_page": 0,
                "src_row": 0
            },
            "para": "河北省促进民间投资高质量发展的若干措施",
            "nodes": [],
            "properties": [],
            "relations": []
        }
    ]
    create_graph(json_contents)
    # print(get_node_by_origin_name("资产总计"))
    # add_node("Alice", "phone", "1888")
    # get_all_nodes()

    ontology = get_ontology()
    with open("ontology.json", 'w', encoding='utf-8') as f:
        json.dump(ontology, f, ensure_ascii=False, indent=4)
    # # print('\n'.join(get_entities_info(["资产总计_1", "资产总计_2"])))
    # pass

    # 删除所有数据
    # clear_graphdb()