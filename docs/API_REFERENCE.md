# 📚 API Reference

Complete reference for the Data Pipeline Agents system APIs and interfaces.

## 🏗️ Core Architecture

### AgentRegistry

Central registry for managing all agents.

```python
from data_pipeline_agents.agents import AgentRegistry

# Get available agents
agents = AgentRegistry.list_available_agents()
# Returns: ['DataAnalyst', 'DataEngineer', 'DataScientist']

# Get specific agent
agent = AgentRegistry.get_agent("DataAnalyst")

# Execute query
response = agent.invoke({"input": "Show top customers"})
```

### BaseAgent

Foundation class for all agents.

```python
from data_pipeline_agents.agents.base_agent import BaseAgent

class CustomAgent(BaseAgent):
    def __init__(self):
        super().__init__("CustomAgent", "Description of custom agent")
    
    def invoke(self, input_data: dict) -> dict:
        # Your agent logic here
        return {"output": "Response"}
```

## 🔄 Workflows

### SimpleRouter

Routes queries to the most appropriate single agent.

```python
from data_pipeline_agents.workflows import SimpleRouter

router = SimpleRouter()

# Route a query (returns agent name)
destination = router.route_query("Show me sales data")
# Returns: "DataAnalyst"

# Execute query with routing
result = router.execute_query("Analyze customer demographics")
# Returns: {"agent": "DataAnalyst", "output": "...", "destination": "DataAnalyst"}
```

### CollaborativeWorkflow

Enables multi-agent collaboration with delegation.

```python
from data_pipeline_agents.workflows import CollaborativeWorkflow

workflow = CollaborativeWorkflow()

# Execute collaborative workflow
result = workflow.execute("Analyze sales and build prediction model")
# Returns: {
#     "query": "...",
#     "results": [
#         {"agent": "DataAnalyst", "content": "...", "step": 1},
#         {"agent": "DataScientist", "content": "...", "step": 2}
#     ],
#     "workflow_complete": True
# }
```

### BasicRoutingWorkflow

Conditional entry point routing with LangGraph.

```python
from data_pipeline_agents.workflows import BasicRoutingWorkflow

workflow = BasicRoutingWorkflow()
result = workflow.execute("Create visualization of top products")
```

## ⚙️ Configuration

### Settings

Type-safe configuration with Pydantic validation.

```python
from data_pipeline_agents.config import get_settings

settings = get_settings()

# Access configuration
api_key = settings.openai.api_key
model = settings.openai.model
db_host = settings.database.host

# Configuration structure
class Settings:
    openai: OpenAIConfig
    database: DatabaseConfig

class OpenAIConfig:
    api_key: str
    model: str = "gpt-4"
    temperature: float = 0.0

class DatabaseConfig:
    host: str
    port: int = 5432
    database: str
    username: str
    password: str
```

### Database

Database connection management.

```python
from data_pipeline_agents.config.database import get_db_connection

# Get database connection
conn = get_db_connection()

# Use with context manager
with get_db_connection() as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM customers LIMIT 5")
        results = cur.fetchall()
```

## 🛠️ Tools

### Analytics Tools

Located in `data_pipeline_agents.tools.analytics`

#### EDA (Exploratory Data Analysis)
```python
from data_pipeline_agents.tools.analytics.eda import perform_advanced_eda

# Perform EDA on a table
result = perform_advanced_eda("customers")
# Returns detailed analysis with statistics and visualizations
```

#### ML Models
```python
from data_pipeline_agents.tools.analytics.ml_models import build_advanced_ml_model

# Build ML model
result = build_advanced_ml_model(
    table_name="orders",
    target_column="order_total",
    model_config='{"algorithms": ["random_forest", "xgboost"]}'
)
```

#### Clustering
```python
from data_pipeline_agents.tools.analytics.clustering import perform_clustering_analysis

# Customer segmentation
result = perform_clustering_analysis(
    table_name="customers",
    features='["age", "annual_income", "spending_score"]'
)
```

### Database Tools

Located in `data_pipeline_agents.tools.database`

#### Queries
```python
from data_pipeline_agents.tools.database.queries import execute_sql_query

# Execute SQL query
result = execute_sql_query("SELECT COUNT(*) FROM orders")
```

#### Operations
```python
from data_pipeline_agents.tools.database.operations import create_table_backup

# Create table backup
result = create_table_backup("customers", "customers_backup_2024")
```

### Engineering Tools

Located in `data_pipeline_agents.tools.engineering`

#### Data Quality
```python
from data_pipeline_agents.tools.engineering.quality import assess_data_quality

# Assess data quality
result = assess_data_quality("orders")
# Returns comprehensive quality report
```

#### Pipelines
```python
from data_pipeline_agents.tools.engineering.pipelines import create_data_pipeline

# Create ETL pipeline
result = create_data_pipeline(
    source_table="raw_orders",
    target_table="clean_orders",
    pipeline_config='{"steps": ["remove_nulls", "deduplicate"]}'
)
```

## 🌐 Web Interface

### Components

Reusable UI components in `data_pipeline_agents.web.components`

#### AgentInterface
```python
from data_pipeline_agents.web.components import AgentInterface

# Show agent page
AgentInterface.show_agent_page("Data Analyst", agent_creator)

# Show collaborative interface
AgentInterface.show_collaborative_interface()
```

#### ChatHistory
```python
from data_pipeline_agents.web.components import ChatHistory

# Add to history
ChatHistory.add_to_history("DataAnalyst", "Query", "Response")

# Show history page
ChatHistory.show_history()
```

### Utilities

Web utility functions in `data_pipeline_agents.web.utils`

#### Agent Loader
```python
from data_pipeline_agents.web.utils import get_cached_agents

# Get cached agents for web interface
agents = get_cached_agents()
```

## 🖥️ CLI Interface

### Command Line Usage

```bash
# Basic usage
data-pipeline-agents "Your query here"

# Collaborative mode
data-pipeline-agents --collaborative "Complex multi-agent query"

# Simple routing
data-pipeline-agents --simple "Direct query"
```

### Programmatic CLI

```python
from data_pipeline_agents.cli import execute_basic_workflow

# Execute workflows programmatically
execute_basic_workflow("Analyze customer data")
```

## 🧪 Testing Framework

### Test Utilities

```python
# Fixtures available in tests
from tests.fixtures.sample_data import SAMPLE_QUERIES, SAMPLE_AGENT_RESPONSES

# Mock configurations
from tests.conftest import mock_settings, mock_database, mock_openai
```

### Test Structure

```python
# Unit test example
def test_agent_creation(mock_settings):
    from data_pipeline_agents.agents import AgentRegistry
    agent = AgentRegistry.get_agent("DataAnalyst")
    assert agent is not None

# Integration test example  
def test_workflow_execution(mock_database, mock_openai):
    from data_pipeline_agents.workflows import BasicRoutingWorkflow
    workflow = BasicRoutingWorkflow()
    result = workflow.execute("Test query")
    assert result["workflow_complete"] is True
```

## 🔧 Extension Points

### Creating Custom Agents

```python
from data_pipeline_agents.agents.base_agent import BaseAgent
from data_pipeline_agents.agents.registry import AgentRegistry

class CustomDataAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="CustomDataAgent",
            description="Custom agent for specialized data tasks"
        )
        # Add custom tools
        self.tools.extend([custom_tool_1, custom_tool_2])
    
    def invoke(self, input_data: dict) -> dict:
        # Custom agent logic
        query = input_data["input"]
        result = self.process_query(query)
        return {"output": result}

# Register custom agent
AgentRegistry.register_agent("CustomDataAgent", CustomDataAgent)
```

### Creating Custom Tools

```python
from langchain.tools import tool

@tool
def custom_analysis_tool(data_source: str, analysis_type: str) -> str:
    """
    Perform custom analysis on data source.
    
    Args:
        data_source: Name of the data source to analyze
        analysis_type: Type of analysis to perform
        
    Returns:
        Analysis results and insights
    """
    # Your custom tool logic here
    return f"Custom analysis completed on {data_source}"
```

### Creating Custom Workflows

```python
from data_pipeline_agents.workflows.base import BaseWorkflow

class CustomWorkflow(BaseWorkflow):
    def __init__(self):
        super().__init__()
        # Custom workflow initialization
    
    def execute(self, query: str) -> dict:
        # Custom workflow logic
        return {"query": query, "results": [], "workflow_complete": True}
```

## 📊 Response Formats

### Standard Agent Response
```python
{
    "input": "User query",
    "output": "Agent response",
    "agent": "AgentName",
    "timestamp": "2024-01-01T12:00:00Z"
}
```

### Workflow Response
```python
{
    "query": "Original user query",
    "results": [
        {
            "agent": "DataAnalyst",
            "content": "Agent response content",
            "step": 1
        }
    ],
    "workflow_complete": True
}
```

### Error Response
```python
{
    "error": True,
    "message": "Error description",
    "details": "Detailed error information"
}
```

## 🔐 Security Considerations

- **Environment Variables**: All sensitive data (API keys, passwords) stored in `.env`
- **Input Validation**: Pydantic models validate all configuration
- **SQL Injection Prevention**: Parameterized queries used throughout
- **Access Control**: Database connections properly managed and closed

## 📈 Performance Tips

- **Agent Caching**: Agents are cached after first creation
- **Database Pooling**: Connection pooling for production deployments
- **Async Support**: Framework ready for async operations
- **Memory Management**: Proper resource cleanup in all tools

This API reference provides the foundation for extending and customizing the Data Pipeline Agents system. For more examples, check the `tests/` directory and existing implementations in `src/data_pipeline_agents/`.