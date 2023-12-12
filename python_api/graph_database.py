from neo4j import GraphDatabase

from utils import *
import json

LOG_FILE = 'api.log'

def format_string(string):
    if string and (type(string) == str):
        string = string.replace(".", "")
        string = string.replace(",", "")
        string = string.replace("。", "")
        string = string.replace("，", "")
        string = string.replace("/", "")
        string = string.replace("#", "")
        string = string.replace("(", "")
        string = string.replace(")", "")
        string = string.replace("（", "")
        string = string.replace("）", "")
        string = string.replace("[", "")
        string = string.replace("]", "")
        string = string.replace("【", "")
        string = string.replace("】", "")
        string = string.replace(" ", "")
    if type(string) == dict:
        string = None
    return string

def format_list(string_list):
    return [format_string(string) for string in string_list]

def create_graph(content):
    nodes = []              # list of ["张三", "rdf:type", "学生"]
    properties = []         # list of ["张三", "学号", "20210101"]
    relations = []          # list of ["高一三班", "学生", "张三"]
    name_to_label = {}      # dict of {"张三": "学生"}

    def check_node(name):
        if name not in name_to_label:
            add_node("Default", name)
            name_to_label[name] = "Default"

    for sheet in content:
        nodes = nodes + [format_list(string_list) for string_list in sheet["nodes"]]
        properties = properties + [format_list(string_list) for string_list in sheet["properties"]]
        relations = relations + [format_list(string_list) for string_list in sheet["relations"]]

    nodes = [node for node in nodes if node[0]]
    properties = [n_property for n_property in properties if n_property[0]]
    relations = [relation for relation in relations if relation[0] and relation[2]]

    print("Start creating graph...")
    print("Nodes:\n", nodes)
    print("Properties:\n", properties)
    print("Relations:\n", relations)

    for node in nodes:
        name_to_label[node[0]] = node[2]
        add_node(node[2], node[0])

    for n_property in properties:
        check_node(n_property[0])
        add_property(name_to_label[n_property[0]], n_property[0], n_property[1], n_property[2])

    for relation in relations:
        check_node(relation[0])
        check_node(relation[2])
        add_relation(name_to_label[relation[0]], name_to_label[relation[2]], relation[0], relation[2], relation[1])

def add_node(label, name):
    try:
        with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
            driver.verify_connectivity()
            summary = driver.execute_query(
                "MERGE (:{label} {{name: '{name}'}})".format(label=label, name=name),
                database_="neo4j"
            ).summary

            print("Created {nodes_created} nodes in {time} ms.".format(
                nodes_created=summary.counters.nodes_created,
                time=summary.result_available_after
            ))
    except Exception as e:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)


def add_property(label, name, n_property, n_value):
    try:
        print("Add property: ", label, name, n_property, n_value)
        with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
            driver.verify_connectivity()
            summary = driver.execute_query(
                "MATCH (p:{label} {{name: '{name}'}}) SET p.{n_property} = '{n_value}'".format(
                    label=label,
                    name=name,
                    n_property=n_property,
                    n_value=n_value
                ),
                database_="neo4j"
            ).summary

            print("Set nodes in {time} ms.".format(
                time=summary.result_available_after
            ))
    except Exception as e:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)

def add_relation(label_from, label_to, name_from, name_to, relation):
    try:
        with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
            driver.verify_connectivity()
            summary = driver.execute_query(
                "MATCH (p:{label_from} {{name: '{name_from}'}}), \
                (q:{label_to} {{name: '{name_to}'}}) \
                MERGE (p)-[:{relation}]->(q)".format(
                    label_from=label_from,
                    label_to=label_to,
                    name_from=name_from,
                    name_to=name_to,
                    relation=relation
                ),
                database_="neo4j"
            ).summary

            print("Added relationships in {time} ms.".format(
                time=summary.result_available_after
            ))
    except Exception as e:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            print(f"Error: {e}", file=f)

def get_all_nodes():
    with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
        driver.verify_connectivity()
        records, summary, keys = driver.execute_query(
            "MATCH (p:Person) RETURN p.name AS name",
            database_="neo4j",
        )
        # Loop through results and do something with them
        for record in records:  
            print(record.data())  # obtain record as dict
        # Summary information  
        print("The query `{query}` returned {records_count} records in {time} ms.".format(
            query=summary.query, records_count=len(records),
            time=summary.result_available_after
        ))

def get_ontology():
    with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
        driver.verify_connectivity()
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

        formatted_output = "- Entities:\n"
        for str in [f"{key}: Attributes include {', '.join(value)}" for key, value in entities.items()]:
            formatted_output += "   + " + str + "\n"
        
        formatted_output += "- Relationships:\n"

        for str in [f"{item['p']}: connects {item['s']}  to {item['o']} " for item in relations]:
            formatted_output += "   + " + str + "\n"

        # print(formatted_output)

        ontology = {"entities": list(entities.keys()), "properties": entities, "relationships": relations}
        with open("ontology.json", 'w', encoding='utf-8') as f:
            json.dump(ontology, f, ensure_ascii=False, indent=4)
        return ontology

def exec_query(cypher_query):
    with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
        driver.verify_connectivity()
        records, summary, keys = driver.execute_query(
            cypher_query,
            database_="neo4j",
        )
        return records

if __name__ == "__main__":
    # add_node("Alice", "phone", "1888")
    # get_all_nodes()
    get_ontology()
