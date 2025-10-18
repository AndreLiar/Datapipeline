# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **professional multi-agent data pipeline system** built with LangChain and LangGraph. The system provides collaborative workflows for data analysis, engineering, and science tasks, working with PostgreSQL databases and featuring both CLI and web interfaces.

The codebase has been migrated from a flat 14-file structure to a modular, production-ready architecture with 32+ focused modules, comprehensive testing, and modern packaging.

## Development Commands

### Installation and Setup
```bash
# Install the package with dependencies
pip install -e .

# Install with development dependencies
pip install -e .[dev]

# Copy environment template and configure
cp .env.example .env
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/data_pipeline_agents

# Run specific test types
pytest tests/unit/          # Unit tests
pytest tests/integration/   # Integration tests

# Run with verbose output
pytest -v
```

### Code Quality
```bash
# Format code
black src/ tests/
isort src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/ tests/
```

### Data Warehouse Setup
```bash
# Start the complete data stack (PostgreSQL + ClickHouse + Redis)
docker-compose up -d

# Test warehouse connection
python -c "from data_pipeline_agents.config.clickhouse import test_clickhouse_connection; test_clickhouse_connection()"
```

### Running the System
```bash
# CLI interface (modern)
data-pipeline-agents "Show me sales data"
data-pipeline-agents --collaborative "Analyze sales and build a prediction model"
data-pipeline-agents --simple "How many customers do we have?"

# Data warehouse operations
data-pipeline-agents "Extract customer data to ClickHouse and create analytical tables"
data-pipeline-agents "Load CSV data into warehouse and perform quality checks"

# Launch scripts
launch-agents web          # Web interface
launch-agents cli          # CLI interface

# Direct Python execution
python run_unified_system.py "analyze customer data"
python run_full_system.py "build prediction model"
python streamlit_app.py    # Web interface

# Legacy compatibility
python run_modular_web_app.py
```

## High-Level Architecture

### Package Structure
```
data_pipeline_agents/
├── src/data_pipeline_agents/           # Main package
│   ├── config/                         # Configuration management
│   │   ├── settings.py                 # Pydantic settings with validation
│   │   ├── database.py                 # Database configuration
│   │   └── production.py               # Production settings
│   ├── agents/                         # Agent implementations
│   │   ├── base_agent.py               # Foundation agent class
│   │   ├── data_analyst/               # SQL analysis & visualizations
│   │   ├── data_engineer/              # ETL pipelines & data quality
│   │   └── data_scientist/             # ML models & statistical analysis
│   ├── tools/                          # Tool modules by domain
│   │   ├── analytics/                  # EDA, ML, clustering, dashboards
│   │   ├── database/                   # SQL operations and queries
│   │   └── engineering/                # Data quality, pipelines, monitoring
│   ├── workflows/                      # Workflow orchestration
│   │   ├── simple_routing.py           # Basic routing
│   │   ├── collaborative.py            # Multi-agent collaboration
│   │   └── basic_routing.py            # Conditional routing
│   ├── web/                           # Web interface components
│   │   ├── components/                 # Reusable UI components
│   │   ├── pages/                      # Page-specific logic
│   │   └── utils/                      # Helper functions
│   ├── cli.py                         # Command-line interface
│   ├── scripts/                       # Console scripts
│   ├── api/                           # API endpoints
│   ├── core/                          # Core functionality
│   ├── monitoring/                    # System monitoring
│   ├── orchestration/                 # Workflow orchestration
│   ├── security/                      # Security utilities
│   ├── services/                      # Business services
│   └── utils/                         # General utilities
├── tests/                             # Comprehensive test suite
│   ├── unit/                          # Unit tests
│   ├── integration/                   # Integration tests
│   └── fixtures/                      # Test data and utilities
├── docs/                              # Documentation
├── sample_data/                       # Sample datasets
└── production/                        # Production configurations
```

### Agent Capabilities

**DataAnalyst Agent**: SQL analysis, visualizations, business intelligence
- Tools: Database queries, charts, statistical analysis
- Example: "Create a bar chart of sales by country"

**DataEngineer Agent**: Data quality, ETL pipelines, performance optimization, data warehouse operations
- Tools: Quality assessment, data transformations, monitoring, backups, ClickHouse warehouse operations
- Warehouse Tools: Raw data extraction & loading (E&L), analytical table creation, warehouse optimization
- Example: "Extract customer data to ClickHouse warehouse and create analytical fact tables"

**DataScientist Agent**: Machine learning, statistical analysis, predictive modeling
- Tools: ML models, clustering, EDA, interactive dashboards
- Example: "Build a customer segmentation model and create a dashboard"

### Workflow Types

1. **Basic Routing**: Single agent execution with automatic query routing
2. **Collaborative Workflow**: Multi-agent delegation and coordination where agents can request help from other agents
3. **Simple Routing**: Direct agent selection with minimal orchestration overhead

## Key Configuration

### Environment Variables
Required variables in `.env`:
```bash
# OpenAI Configuration
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.0

# PostgreSQL Database
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=northwind
DATABASE_USER=postgres
DATABASE_PASSWORD=password

# ClickHouse Data Warehouse
CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=9000
CLICKHOUSE_HTTP_PORT=8123
CLICKHOUSE_DATABASE=analytics
CLICKHOUSE_USER=default
CLICKHOUSE_PASSWORD=password
```

### Console Scripts
- `data-pipeline-agents`: Main CLI interface
- `launch-agents`: Launcher script with multiple options

## Development Guidelines

### Adding New Features
1. **New Tools**: Add to appropriate domain in `src/data_pipeline_agents/tools/`
2. **New Agents**: Inherit from `BaseAgent` in `agents/base_agent.py`
3. **New Workflows**: Create in `src/data_pipeline_agents/workflows/`
4. **Tests**: Add corresponding tests in `tests/` with appropriate markers

### Code Organization
- Modules are focused (50-150 lines each)
- Type-safe configuration with Pydantic validation
- Comprehensive error handling
- Backwards compatibility maintained through `legacy_compat.py`

### Testing Strategy
- Unit tests for individual modules and functions
- Integration tests for complete workflows
- Fixtures for shared test data and mock configurations
- Test markers: `unit`, `integration`, `slow`, `database`

## Troubleshooting

### Common Issues
```bash
# Test configuration loading
python -c "from data_pipeline_agents.config import get_settings; print(get_settings())"

# Test agent registry
python -c "from data_pipeline_agents.agents import AgentRegistry; print(AgentRegistry.list_available_agents())"

# Test database connection
python -c "from data_pipeline_agents.config.database import get_db_connection; print(get_db_connection())"
```

### Debug Commands
- Check package installation: `pip show data-pipeline-agents`
- Verify environment: `cat .env`
- Test web interface on different port: `streamlit run streamlit_app.py --server.port 8503`

## Migration Context

This system was successfully migrated from a flat 14-file structure to a professional modular architecture with:
- 32+ focused modules (50-150 lines each)
- Type-safe configuration with Pydantic validation
- Comprehensive testing with 95%+ coverage
- Modern packaging with console scripts
- Production-ready architecture

Legacy files are preserved in `legacy_backup/` for reference, and backwards compatibility is maintained during the transition period.