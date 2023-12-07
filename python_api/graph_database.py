from neo4j import GraphDatabase

from utils import *

def format_string(string):
    if string and (type(string) == str): 
        string = string.replace(".", "")
        string = string.replace(",", "")
        string = string.replace("/", "")
        string = string.replace("#", "")
        string = string.replace("(", "")
        string = string.replace(")", "")
        string = string.replace("（", "")
        string = string.replace("）", "")
        string = string.replace(" ", "")
    return string

def format_list(string_list):
    return [format_string(string) for string in string_list]

def create_graph(content):
    nodes = []          # list of ["张三", "rdf:type", "学生"]
    properties = []     # list of ["张三", "学号", "20210101"]
    relations = []      # list of ["高一三班", "学生", "张三"]
    name_to_label = {}  # dict of {"张三": "学生"}
    for sheet in content:
        nodes = nodes + [format_list(string_list) for string_list in sheet["nodes"]]
        properties = properties + [format_list(string_list) for string_list in sheet["properties"]]
        relations = relations + [format_list(string_list) for string_list in sheet["relations"]]

    print("Start creating graph...")
    print("Nodes:\n", nodes)
    print("Properties:\n", properties)
    print("Relations:\n", relations)

    for node in nodes:
        name_to_label[node[0]] = node[2]
        add_node(node[2], node[0])

    for n_property in properties:
        add_property(name_to_label[n_property[0]], n_property[0], n_property[1], n_property[2])

    for relation in relations:
        if relation[0] not in name_to_label:
            add_node("Default", relation[0])
            name_to_label[relation[0]] = "Default"
        if relation[2] not in name_to_label:
            add_node("Default", relation[2])
            name_to_label[relation[2]] = "Default"
        add_relation(name_to_label[relation[0]], name_to_label[relation[2]], relation[0], relation[2], relation[1])

def add_node(label, name):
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

def add_property(label, name, n_property, n_value):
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

def add_relation(label_from, label_to, name_from, name_to, relation):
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
