import yaml
from neo4j import GraphDatabase


# ==========================================
# 1. NEO4J CONNECTION
# ==========================================

URI = "bolt://localhost:7687"
USERNAME = "neo4j"
PASSWORD = "Bilal@bilal@123"


driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)


# ==========================================
# 2. LOAD THE SI DESCRIPTION
# ==========================================

with open("mock-si.yaml", "r", encoding="utf-8") as file:
    si = yaml.safe_load(file)


# ==========================================
# 3. CREATE NODES
# ==========================================

def create_node(tx, label, entity):
    query = f"""
    MERGE (n:{label} {{id: $id}})
    SET n.name = $name
    """

    tx.run(
        query,
        id=entity["id"],
        name=entity["name"]
    )


# ==========================================
# 4. CREATE RELATIONSHIPS
# ==========================================

def create_relationship(tx, relationship):

    query = f"""
    MATCH (a {{id: $from_id}})
    MATCH (b {{id: $to_id}})
    MERGE (a)-[r:{relationship["type"]}]->(b)
    """

    tx.run(
        query,
        from_id=relationship["from"],
        to_id=relationship["to"]
    )


# ==========================================
# 5. SYNCHRONIZE WITH NEO4J
# ==========================================

with driver.session() as session:

    # Create all nodes
    for entity_type, entities in si.items():

        if entity_type == "relationships":
            continue

        # Convert YAML name to Neo4j label
        label = {
            "applications": "Application",
            "apis": "API",
            "databases": "Database",
            "processes": "BusinessProcess",
            "capabilities": "BusinessCapability",
            "data_entities": "DataEntity"
        }.get(entity_type)

        if label is None:
            continue

        for entity in entities:

            session.execute_write(
                create_node,
                label,
                entity
            )


    # Create all relationships
    for relationship in si["relationships"]:

        session.execute_write(
            create_relationship,
            relationship
        )


# ==========================================
# 6. CLOSE CONNECTION
# ==========================================

driver.close()

print("Synchronization completed successfully!")