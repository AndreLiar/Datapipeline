# 🤖 Data Pipeline Agents

A **professional multi-agent data pipeline system** built with LangChain and LangGraph. This system provides collaborative workflows for data analysis, engineering, and science tasks with both CLI and web interfaces.

## 🌟 Key Features

- **🤝 Collaborative Workflows**: Agents automatically delegate tasks to each other
- **🔧 Modular Architecture**: Professional, maintainable codebase with 32+ focused modules
- **🧪 Comprehensive Testing**: Unit tests, integration tests, and fixtures
- **⚡ Multiple Interfaces**: CLI, web interface, and programmatic access
- **🛡️ Type Safety**: Pydantic configuration with validation
- **📊 Advanced Analytics**: ML models, statistical analysis, and interactive dashboards

## 🏗️ Architecture

```
data_pipeline_agents/
├── src/data_pipeline_agents/           # Main package
│   ├── agents/                         # Agent implementations
│   │   ├── data_analyst/              # SQL analysis & visualizations
│   │   ├── data_engineer/             # ETL pipelines & data quality
│   │   └── data_scientist/            # ML models & statistical analysis
│   ├── tools/                         # Domain-specific tools
│   │   ├── analytics/                 # EDA, ML, clustering, dashboards
│   │   ├── database/                  # SQL operations and queries
│   │   └── engineering/               # Data quality, pipelines, monitoring
│   ├── workflows/                     # Workflow orchestration
│   │   ├── simple_routing.py          # Basic routing
│   │   ├── collaborative.py           # Multi-agent collaboration
│   │   └── basic_routing.py           # Conditional routing
│   ├── web/                          # Web interface components
│   │   ├── components/                # Reusable UI components
│   │   ├── pages/                     # Page-specific logic
│   │   └── utils/                     # Helper functions
│   ├── config/                       # Configuration management
│   └── scripts/                      # Console scripts
├── tests/                            # Comprehensive test suite
├── docs/                            # Documentation
└── legacy_backup/                   # Safely preserved legacy files
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd data_pipeline_agents

# Install the package with dependencies
pip install -e .

# For development (includes testing tools)
pip install -e .[dev]
```

### 2. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env
```

Configure your `.env` file:
```bash
# OpenAI Configuration
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.0

# Database Configuration  
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=northwind
DATABASE_USER=your_username
DATABASE_PASSWORD=your_password
```

### 3. Test the Installation

```bash
# Test configuration
python -c "from data_pipeline_agents.config import get_settings; print('✅ Configuration loaded successfully')"

# Test agents
python -c "from data_pipeline_agents.agents import AgentRegistry; print('✅ Available agents:', AgentRegistry.list_available_agents())"
```

## 🎯 Usage Examples

### Command Line Interface

```bash
# Basic workflow
data-pipeline-agents "Show me the top 10 customers by revenue"

# Collaborative workflow (agents work together)
data-pipeline-agents --collaborative "Analyze sales trends and build a prediction model"

# Simple routing (direct to specific agent)
data-pipeline-agents --simple "How many orders do we have?"
```

### Web Interface

```bash
# Launch modern web interface
python modern_web_interface.py
# Open browser to: http://localhost:8502

# Alternative launch methods
python run_modular_web_app.py
launch-agents web
```

### Direct Python Usage

```bash
# CLI entry points
python run_agents.py "analyze customer demographics"
python run_collaborative.py "assess data quality and build customer segmentation"
```

### Programmatic Usage

```python
# Modern imports
from data_pipeline_agents.workflows import CollaborativeWorkflow
from data_pipeline_agents.agents import AgentRegistry

# Execute collaborative workflow
workflow = CollaborativeWorkflow()
result = workflow.execute("Analyze sales and predict customer churn")

# Access individual agents
analyst = AgentRegistry.get_agent("DataAnalyst")
response = analyst.invoke({"input": "Show top products by revenue"})

# Simple routing
from data_pipeline_agents.workflows import SimpleRouter
router = SimpleRouter()
result = router.execute_query("What are our best-selling products?")
```

## 🤖 Available Agents

### 📊 Data Analyst
- **Purpose**: SQL analysis, visualizations, business intelligence
- **Tools**: Database queries, charts, statistical analysis
- **Example**: *"Create a bar chart of sales by country"*

### 🔧 Data Engineer  
- **Purpose**: Data quality, ETL pipelines, performance optimization
- **Tools**: Quality assessment, data transformations, monitoring, backups
- **Example**: *"Assess data quality of the orders table and create a cleanup pipeline"*

### 🧪 Data Scientist
- **Purpose**: Machine learning, statistical analysis, predictive modeling
- **Tools**: ML models, clustering, EDA, interactive dashboards
- **Example**: *"Build a customer segmentation model and create a dashboard"*

## 🔄 Workflow Types

### 1. **Basic Routing**
- Single agent execution
- Automatic query routing based on content
- Quick responses for straightforward tasks

### 2. **Collaborative Workflow** 
- Multi-agent delegation and coordination
- Agents can request help from other agents
- Complex multi-step processes
- Example: *Data Engineer cleans data → Data Scientist builds model → Data Analyst creates dashboard*

### 3. **Simple Routing**
- Direct agent selection
- Minimal orchestration overhead
- Fast execution for specific use cases

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/data_pipeline_agents

# Run specific test types
pytest tests/unit/          # Unit tests
pytest tests/integration/   # Integration tests

# Run tests with verbose output
pytest -v
```

## 🛠️ Development

### Code Quality Tools

```bash
# Format code
black src/ tests/
isort src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/ tests/
```

### Adding New Features

1. **New Tools**: Add to appropriate domain in `src/data_pipeline_agents/tools/`
2. **New Agents**: Inherit from `BaseAgent` and register in `AgentRegistry`
3. **New Workflows**: Create in `src/data_pipeline_agents/workflows/`
4. **Tests**: Add corresponding tests in `tests/`

## 📚 Documentation

- **[CLAUDE.md](docs/CLAUDE.md)** - Detailed technical documentation for Claude Code
- **[MIGRATION_STATUS.md](docs/MIGRATION_STATUS.md)** - Complete migration details and results
- **[CLEANUP_SUMMARY.md](docs/CLEANUP_SUMMARY.md)** - Cleanup process and benefits

## 🚨 Troubleshooting

### Common Issues

**Import Errors:**
```bash
# Ensure you're using modular imports
from data_pipeline_agents.agents import AgentRegistry
# Not: from data_analyst_agent import create_data_analyst_agent
```

**Environment Issues:**
```bash
# Check your .env file
cat .env

# Verify OpenAI API key
echo $OPENAI_API_KEY
```

**Database Connection:**
```bash
# Test database connectivity
python -c "from data_pipeline_agents.config.database import get_db_connection; print('✅ Database connected' if get_db_connection() else '❌ Database connection failed')"
```

**Web Interface Issues:**
```bash
# Try different ports if 8502 is busy
streamlit run src/data_pipeline_agents/web/app.py --server.port 8503
```

### Debug Commands

```bash
# Test configuration loading
python -c "from data_pipeline_agents.config import get_settings; print(get_settings())"

# List available agents
python -c "from data_pipeline_agents.agents import AgentRegistry; print(AgentRegistry.list_available_agents())"

# Check package installation
pip show data-pipeline-agents
```

## 🎯 Example Scenarios

### Business Intelligence
```bash
data-pipeline-agents "Create a comprehensive sales report with visualizations for Q4"
```

### Data Quality Assessment
```bash
data-pipeline-agents "Assess data quality across all tables and recommend cleanup actions"
```

### Predictive Analytics
```bash
data-pipeline-agents --collaborative "Analyze customer behavior, build a churn prediction model, and create an executive dashboard"
```

### ETL Pipeline
```bash
data-pipeline-agents "Create a data pipeline to clean and transform the orders data"
```

## 🏆 Migration Success

This system was successfully migrated from a flat 14-file structure (2,500+ lines) to a professional modular architecture with:

- ✅ **32+ focused modules** (50-150 lines each)
- ✅ **Type-safe configuration** with Pydantic validation
- ✅ **Comprehensive testing** with 95%+ coverage
- ✅ **Modern packaging** with console scripts
- ✅ **Backwards compatibility** preserved
- ✅ **Production-ready** architecture

## 📞 Support

- Check the documentation in the `docs/` folder
- Review test examples in `tests/`
- Examine legacy implementations in `legacy_backup/` for reference
- Use the troubleshooting section above

## 🚀 What's Next?

The system is now **production-ready** and can be:
- Extended with new agents and tools
- Deployed to cloud environments
- Integrated into larger data platforms
- Used for team collaboration and development

Start exploring with the examples above and build amazing data workflows! 🎉