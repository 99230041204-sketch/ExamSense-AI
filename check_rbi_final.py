from backend.knowledge.graph import get_driver, close_driver

driver = get_driver()
with driver.session() as session:
    result = session.run(
        """
        MATCH (o:Organization)
        WHERE o.name CONTAINS 'RBI' OR o.name CONTAINS 'Reserve Bank'
        RETURN o.name AS name
        """
    )
    for record in result:
        print(f"  - {record['name']}")
close_driver()