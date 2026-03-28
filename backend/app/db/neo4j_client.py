"""Neo4j driver singleton – connect once, reuse everywhere."""

from typing import Optional
from neo4j import GraphDatabase
from backend.app.config import settings


class Neo4jClient:
    """Thin wrapper around the official Neo4j Python driver."""

    _driver = None

    @classmethod
    def get_driver(cls):
        if cls._driver is None:
            cls._driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
            )
        return cls._driver

    @classmethod
    def close(cls):
        if cls._driver is not None:
            cls._driver.close()
            cls._driver = None

    @classmethod
    def verify_connectivity(cls) -> bool:
        """Return True if we can reach Neo4j, False otherwise."""
        try:
            driver = cls.get_driver()
            driver.verify_connectivity()
            return True
        except Exception:
            return False

    @classmethod
    def run_query(cls, query: str, parameters: Optional[dict] = None):
        """Execute a Cypher query and return a list of record dicts."""
        driver = cls.get_driver()
        with driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
