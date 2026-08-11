from backend.app.config import get_settings


def main() -> None:
    settings = get_settings()
    if not settings.neo4j_configured:
        print("Neo4j is disabled or credentials are incomplete.")
        return

    from neo4j import GraphDatabase

    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_username, settings.neo4j_password),
    )
    try:
        driver.verify_connectivity()
        database = settings.neo4j_database.strip() or None
        with driver.session(database=database) as session:
            record = session.run("RETURN 1 AS ok").single()
            print(f"Neo4j connection OK. Query result={record['ok']}")
            print(f"Database={'home database' if database is None else database}")
    finally:
        driver.close()


if __name__ == "__main__":
    main()
