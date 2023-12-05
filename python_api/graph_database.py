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

if __name__ == "__main__":
    add_node("Alice", "phone", "1888")
    get_all_nodes()
