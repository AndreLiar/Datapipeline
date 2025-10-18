# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **professional multi-agent data pipeline system** built with LangChain and LangGraph. The system has been **completely migrated from a flat 14-file structure to a modular, production-ready architecture** with over 32 focused modules, comprehensive testing, and modern packaging.

The system provides collaborative workflows for data analysis, engineering, and science tasks, working with PostgreSQL databases and featuring both CLI and web interfaces.

## 🏗️ Modern Architecture (Post-Migration)

The system now uses a **professional modular structure** with clear separation of concerns:

### Package Structure
```
data_pipeline_agents/
├── src/data_pipeline_agents/           # Main package
│   ├── config/                         # Configuration management
│   │   ├── settings.py                 # Pydantic settings with validation
│   │   └── database.py                 # Database configuration
│   ├── agents/                         # Agent implementations
│   │   ├── base_agent.py               # Foundation agent class
│   │   ├── registry.py                 # Centralized agent management
│   │   ├── data_analyst/agent.py       # Data analyst implementation
│   │   ├── data_engineer/agent.py      # Data engineer implementation
│   │   └── data_scientist/agent.py     # Data scientist implementation
│   ├── tools/                          # Tool modules by domain
│   │   ├── analytics/                  # Analytics tools
│   │   ├── database/                   # Database tools
│   │   └── engineering/                # Engineering tools
│   ├── workflows/                      # Workflow orchestration
│   │   ├── simple_routing.py           # Basic routing
│   │   ├── collaborative.py            # Multi-agent collaboration
│   │   └── basic_routing.py            # Conditional routing
│   ├── web/                           # Web interface components
│   │   ├── components/                 # Reusable UI components
│   │   ├── pages/                      # Page-specific logic
│   │   └── utils/                      # Helper functions
│   ├── cli.py                         # Command-line interface
│   └── scripts/                       # Console scripts
├── tests/                             # Comprehensive test suite
│   ├── unit/                          # Unit tests
│   ├── integration/                   # Integration tests
│   └── fixtures/                      # Test data and utilities
├── pyproject.toml                     # Modern packaging configuration
└── Multiple entry points for compatibility
```

### Key Architectural Improvements

1. **Modular Design**: Large 640+ line files split into focused 50-150 line modules
2. **Type Safety**: Pydantic configuration with validation and environment variable support
3. **Testing**: Comprehensive test coverage with unit, integration, and fixture support
4. **Modern Packaging**: Python packaging best practices with console scripts
5. **Developer Experience**: Black, isort, mypy, pytest configuration
6. **Backwards Compatibility**: Legacy imports still work during transition

## 🤖 Agent Capabilities

### DataAnalyst Agent (`src/data_pipeline_agents/agents/data_analyst/`)
- **SQL Analysis**: Execute complex database queries
- **Visualizations**: Create charts, graphs, and statistical plots
- **Business Intelligence**: Generate insights and reports
- **Tools**: Located in `src/data_pipeline_agents/tools/analytics/`

### DataEngineer Agent (`src/data_pipeline_agents/agents/data_engineer/`)
- **Data Quality**: Comprehensive quality assessment and monitoring
- **ETL Pipelines**: Build and manage data transformation workflows
- **Performance**: Database optimization and index management
- **Monitoring**: Automated backup and change detection
- **Tools**: Located in `src/data_pipeline_agents/tools/engineering/`

### DataScientist Agent (`src/data_pipeline_agents/agents/data_scientist/`)
- **Machine Learning**: Multi-algorithm model training with cross-validation
- **Statistical Analysis**: Hypothesis testing, confidence intervals
- **Clustering**: Customer segmentation with PCA visualization
- **Dashboards**: Interactive Plotly-based analytics dashboards
- **EDA**: Automated exploratory data analysis
- **Tools**: Located in `src/data_pipeline_agents/tools/analytics/`

## 🔧 Setup and Configuration

### Modern Installation (Recommended)
```bash
# Install the package
pip install -e .

# Or install with development dependencies
pip install -e .[dev]
```

### Environment Configuration
1. **Copy environment template**:
   ```bash
   cp .env.example .env
   ```

2. **Configure your settings** in `.env`:
   ```bash
   OPENAI_API_KEY=sk-your-actual-openai-api-key-here
   OPENAI_MODEL=gpt-4
   OPENAI_TEMPERATURE=0.0
   
   DATABASE_HOST=localhost
   DATABASE_PORT=5432
   DATABASE_NAME=northwind
   DATABASE_USER=your_username
   DATABASE_PASSWORD=your_password
   ```

## 🚀 Running the Applications

### Modern CLI (Recommended)
```bash
# Basic workflow
data-pipeline-agents "Show me sales data"

# Collaborative workflow
data-pipeline-agents --collaborative "Analyze sales and build a prediction model"

# Simple routing
data-pipeline-agents --simple "How many customers do we have?"
```

### Launch Scripts
```bash
# Web interface
launch-agents web
# Opens at: http://localhost:8502

# CLI interface
launch-agents cli

# Collaborative workflow
launch-agents collaborative "Build a customer segmentation model"
```

### Direct Python Usage
```bash
# Modern entry points
python run_agents.py "analyze customer data"
python run_collaborative.py "build prediction model and create dashboard"
python modern_web_interface.py

# Legacy compatibility (still works)
python run_modular_web_app.py
```

### Programmatic Usage
```python
# Modern imports
from data_pipeline_agents.workflows import CollaborativeWorkflow
from data_pipeline_agents.agents import AgentRegistry

# Execute workflows
workflow = CollaborativeWorkflow()
result = workflow.execute("Analyze sales trends and predict future revenue")

# Access agents
agent = AgentRegistry.get_agent("DataAnalyst")
response = agent.invoke({"input": "Show top customers"})

# Legacy compatibility (still works during transition)
from data_pipeline_agents.legacy_compat import create_data_analyst_agent
agent = create_data_analyst_agent()
```

## 🔄 Workflow Types

### 1. Basic Routing
- Single agent execution
- Automatic query routing
- Quick responses for simple tasks

### 2. Collaborative Workflow
- Multi-agent delegation
- Cross-agent state sharing
- Complex multi-step processes
- Intelligent task planning

### 3. Simple Routing
- Direct agent selection
- Minimal orchestration
- Fast execution

## 🧪 Testing

### Running Tests
```bash
# All tests
pytest

# Unit tests only
pytest tests/unit/

# Integration tests
pytest tests/integration/

# With coverage
pytest --cov=src/data_pipeline_agents
```

### Test Structure
- **Unit Tests**: Test individual modules and functions
- **Integration Tests**: Test complete workflows end-to-end
- **Fixtures**: Shared test data and mock configurations
- **Mocking**: Comprehensive mocking for external dependencies

## 🏗️ Development Workflows

### Adding New Tools
1. Create tool in appropriate domain module (`tools/analytics/`, `tools/engineering/`, etc.)
2. Add to agent's tool list in agent implementation
3. Write unit tests for the tool
4. Update agent prompts if needed

### Creating New Agents
1. Inherit from `BaseAgent` in `src/data_pipeline_agents/agents/base_agent.py`
2. Implement required methods
3. Register in `AgentRegistry`
4. Add tests in `tests/unit/test_agents.py`

### Adding New Workflows
1. Create workflow in `src/data_pipeline_agents/workflows/`
2. Implement workflow logic with state management
3. Add to CLI options in `cli.py`
4. Write integration tests

## 📁 Migration Status

✅ **MIGRATION COMPLETED**: The system has been successfully migrated from a flat 14-file structure to a professional modular architecture.

### Before Migration
- 14 files, 2,500+ lines
- Large 640+ line files
- No modularity or testing
- Maintenance nightmare

### After Migration  
- 32+ focused modules
- 50-150 lines per module
- Comprehensive test coverage
- Modern packaging and tooling
- Production-ready architecture

See `MIGRATION_STATUS.md` for detailed migration results.

## 🔧 Development Tools

### Code Quality
```bash
# Formatting
black src/ tests/
isort src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/ tests/
```

### Pre-commit Hooks
```bash
# Install pre-commit hooks
pre-commit install

# Run on all files
pre-commit run --all-files
```

## 🚨 Important Notes

### Security
- ✅ API keys managed via environment variables
- ✅ No secrets in code or git
- ✅ Type-safe configuration with validation

### Architecture
- ✅ **Modular structure** - Professional, maintainable architecture
- ✅ **Type safety** - Pydantic validation throughout
- ✅ **Testing** - Comprehensive coverage with mocking
- ✅ **Backwards compatibility** - Legacy imports still work

### Performance
- ✅ Database connection pooling
- ✅ Cached agent loading
- ✅ Optimized imports and structure

### Deployment
- ✅ Multiple entry points for different use cases
- ✅ Console scripts in `pyproject.toml`
- ✅ Docker-ready with environment variable configuration

## 🆘 Troubleshooting

### Common Issues
1. **Import Errors**: Ensure you're using the modular imports from `src/data_pipeline_agents/`
2. **Environment Variables**: Check `.env` file configuration
3. **Database Connection**: Verify database credentials and connectivity
4. **Dependencies**: Run `pip install -e .[dev]` for development setup

### Debug Commands
```bash
# Test configuration
python -c "from data_pipeline_agents.config import get_settings; print(get_settings())"

# Test agent registry
python -c "from data_pipeline_agents.agents import AgentRegistry; print(AgentRegistry.list_available_agents())"

# Test database connection
python -c "from data_pipeline_agents.config.database import get_db_connection; print(get_db_connection())"
```

This system is now **production-ready** with professional architecture, comprehensive testing, and modern development practices. The migration has transformed it from a maintenance nightmare into a scalable, extensible platform for data pipeline operations.