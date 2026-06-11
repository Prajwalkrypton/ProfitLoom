from abc import ABC, abstractmethod
import os
import logging
try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False
import os
import logging
from services.ofi_engine import calculate_financial_impact
from services.recommendation_engine import generate_recommendations
from services.machines_service import machines_service

logger = logging.getLogger(__name__)

class BaseGraphService(ABC):
    @abstractmethod
    def get_causal_chain(self, machine_id: str):
        pass

class Neo4jGraphService(BaseGraphService):
    def __init__(self):
        if not NEO4J_AVAILABLE:
            logger.warning("Neo4j driver is not installed. Run 'pip install neo4j'.")
            self.driver = None
            return
            
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "password")
        try:
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            self.driver = None

    def close(self):
        if self.driver:
            self.driver.close()

    def get_causal_chain(self, machine_id: str):
        if not self.driver:
            return None
        
        query = """
        MATCH p=(m:Machine {machine_id: $machine_id})-[:EXPERIENCES]->(f:FailureEvent)
        -[:CAUSES]->(o:OperationalImpact)-[:CAUSES]->(pl:ProductionLoss)
        -[:RESULTS_IN]->(fi:FinancialImpact)-[:MITIGATED_BY]->(r:Recommendation)
        RETURN p
        """
        # In a real app, you would execute this query.
        # For the demo, we fall back to the mock if the graph isn't populated yet.
        return None

class MockGraphService(BaseGraphService):
    """
    Fallback mock service that builds the causal chain in memory using dictionaries.
    """
    def get_causal_chain(self, machine_id: str):
        # Fetch machine data
        machines_data = machines_service.get_machines()
        machine = next((m for m in machines_data.get('machines', []) if m['machine_id'] == machine_id), None)
        
        if not machine:
            return None
            
        # Determine risk and downtime
        if machine['status'] == "High":
            event_name = "Bearing Failure (Critical)"
            downtime_hours = 4.5
        elif machine['status'] == "Medium":
            event_name = "Spindle Misalignment"
            downtime_hours = 1.2
        else:
            event_name = "Optimal Operation"
            downtime_hours = 0
            
        if downtime_hours == 0:
            return {
                "nodes": [
                    {"id": "m1", "label": "Machine", "title": machine_id},
                    {"id": "e1", "label": "Event", "title": "Normal Operation"}
                ],
                "edges": [
                    {"source": "m1", "target": "e1", "label": "EXPERIENCES"}
                ],
                "context": {
                    "machine_id": machine_id,
                    "status": "Optimal",
                    "message": "Machine is running optimally with no financial exposure."
                }
            }
            
        # Calculate impacts
        financials = calculate_financial_impact(downtime_hours, 150, 5000, 3000)
        
        # Get recommendations to find repair cost & ROI
        recs = generate_recommendations([machine])
        rec = recs[0] if recs else {"repair_cost": 0, "roi": 0, "priority": 1}
        
        # Build the Graph Dictionary
        nodes = [
            {"id": "n1", "label": "Machine", "title": machine_id, "color": "#3b82f6"},
            {"id": "n2", "label": "FailureEvent", "title": event_name, "color": "#ef4444"},
            {"id": "n3", "label": "OperationalImpact", "title": f"{downtime_hours} Hrs Downtime", "color": "#f59e0b"},
            {"id": "n4", "label": "ProductionLoss", "title": f"{financials['lost_units']} Units Lost", "color": "#f97316"},
            {"id": "n5", "label": "FinancialImpact", "title": f"₹{financials['ebitda_impact']/100000:.2f}L EBITDA Loss", "color": "#10b981"},
            {"id": "n6", "label": "Recommendation", "title": f"Priority {rec['priority']} Repair (ROI: {rec['roi']}x)", "color": "#8b5cf6"}
        ]
        
        edges = [
            {"source": "n1", "target": "n2", "label": "EXPERIENCES"},
            {"source": "n2", "target": "n3", "label": "CAUSES"},
            {"source": "n3", "target": "n4", "label": "CAUSES"},
            {"source": "n4", "target": "n5", "label": "RESULTS_IN"},
            {"source": "n5", "target": "n6", "label": "MITIGATED_BY"}
        ]
        
        context = {
            "machine_id": machine_id,
            "failure_probability": rec.get('failure_risk', 82),
            "expected_downtime": downtime_hours,
            "lost_production": financials['lost_units'],
            "revenue_exposure": financials['revenue_loss'],
            "ebitda_exposure": financials['ebitda_impact'],
            "recommended_action": "Replace Critical Components",
            "estimated_cost": rec['repair_cost'],
            "roi": rec['roi']
        }
        
        return {
            "nodes": nodes,
            "edges": edges,
            "context": context
        }

# Export a factory or singleton
def get_graph_service() -> BaseGraphService:
    # Attempt to use Neo4j, but fallback to Mock if unavailable
    # For the immediate demo, we will default to Mock to ensure it works without Docker
    # In a production environment, this would check an env var like USE_MOCK_GRAPH
    if os.getenv("USE_NEO4J", "false").lower() == "true":
        return Neo4jGraphService()
    return MockGraphService()

graph_service = get_graph_service()
