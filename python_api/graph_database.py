from neo4j import GraphDatabase

from utils import *

def add_nodes(triple_list):
    for triple in triple_list:
        label = triple[0] if triple[0] else "Node"
        node_property = triple[1] if triple[1] else "Property"
        node_value = triple[2] if triple[2] else "Value"
        add_node(label, node_property, node_value)

def add_node(label, node_property, node_value):
    with GraphDatabase.driver(neo4j_uri, auth=neo4j_auth) as driver:
        driver.verify_connectivity()
        query = "MERGE (:{label} {{{node_property}: ${node_property}}})".format(
            label=label,
            node_property=node_property,
            node_value=node_value
        )
        print(query)
        summary = driver.execute_query(
            query,
            **{node_property: node_value},
            database_="neo4j",
        ).summary
        print("Created {nodes_created} nodes in {time} ms.".format(
            nodes_created=summary.counters.nodes_created,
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
            type = record["RelationshipType"][0]
            from_entity = record["FromEntity"][0]
            to_entity = record["ToEntity"][0]

            if [type, from_entity, to_entity] not in relations:
                relations.append([type, from_entity, to_entity])
        # print(relations)

        formatted_output = "- Entities:\n"
        for str in [f"{key}: Attributes include {', '.join(value)}" for key, value in entities.items()]:
            formatted_output += "   + " + str + "\n"
        
        formatted_output += "- Relationships:\n"

        for str in [f"{item[0]}: connects {item[1]}  to {item[2]} " for item in relations]:
            formatted_output += "   + " + str + "\n"

        print(formatted_output)
        return formatted_output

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
