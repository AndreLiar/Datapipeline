# 🚀 Getting Started Guide

This guide will help you get the Data Pipeline Agents system up and running in just a few minutes.

## 📋 Prerequisites

- **Python 3.8+** (Python 3.10+ recommended)
- **PostgreSQL database** (for data operations)
- **OpenAI API key** (for AI agent functionality)

## ⚡ Quick Setup (5 minutes)

### 1. Install Dependencies

```bash
# Navigate to project directory
cd data_pipeline_agents

# Install the package
pip install -e .
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env  # or use your preferred editor
```

**Required configuration:**
```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
DATABASE_HOST=localhost
DATABASE_NAME=northwind
DATABASE_USER=your_username
DATABASE_PASSWORD=your_password
```

### 3. Verify Installation

```bash
# Test configuration
python -c "from data_pipeline_agents.config import get_settings; print('✅ Config OK')"

# Test agents
python -c "from data_pipeline_agents.agents import AgentRegistry; print('✅ Agents:', AgentRegistry.list_available_agents())"
```

## 🎯 Try It Out

### Option 1: Web Interface (Recommended for beginners)

```bash
# Launch web interface
python modern_web_interface.py

# Open browser to: http://localhost:8502
```

**What you'll see:**
- 🏠 **Home page** with agent overview
- 📊 **Data Analyst** page for SQL queries and charts  
- 🔧 **Data Engineer** page for data quality and pipelines
- 🧪 **Data Scientist** page for ML models and analysis
- 🤝 **Collaborative** page for multi-agent workflows
- 📈 **Chat History** to track all interactions

### Option 2: Command Line

```bash
# Basic query (auto-routed to appropriate agent)
data-pipeline-agents "Show me the top 5 customers by revenue"

# Collaborative workflow (multiple agents work together)
data-pipeline-agents --collaborative "Analyze customer data and build a segmentation model"

# Direct to specific agent
data-pipeline-agents --simple "How many orders are in the database?"
```

### Option 3: Python Scripts

```bash
# Individual workflows
python run_agents.py "Create a bar chart of sales by country"
python run_collaborative.py "Build a churn prediction model with dashboard"
```

## 📊 Example Queries to Try

### Data Analysis Examples
```bash
"Show me the top 10 products by revenue"
"Create a chart of monthly sales trends"
"What are the demographics of our best customers?"
"Analyze order patterns by region"
```

### Data Engineering Examples  
```bash
"Assess the data quality of the customer table"
"Create a backup of the orders data"
"Monitor data changes in the products table"
"Optimize performance for the customer table"
```

### Data Science Examples
```bash
"Perform exploratory data analysis on customer orders"
"Build a customer segmentation model using clustering"
"Create an interactive sales dashboard"
"Train a model to predict customer lifetime value"
```

### Collaborative Examples
```bash
"Analyze sales data, clean any issues, and build a prediction model"
"Create a comprehensive customer analysis with ML insights and visualizations"
"Build an end-to-end pipeline from data quality to predictive dashboard"
```

## 🛠️ Understanding the System

### Agent Capabilities

**📊 Data Analyst**
- Executes SQL queries
- Creates visualizations (bar charts, line plots, etc.)
- Generates business intelligence reports
- Performs statistical analysis

**🔧 Data Engineer**  
- Assesses data quality with detailed reports
- Creates and manages ETL pipelines
- Monitors data changes and sets up alerts
- Optimizes database performance
- Creates automated backups

**🧪 Data Scientist**
- Builds machine learning models (classification, regression, clustering)
- Performs exploratory data analysis (EDA)
- Creates interactive dashboards with Plotly
- Conducts statistical hypothesis testing
- Generates predictive analytics

### Workflow Types

1. **Simple**: Query → Single Agent → Response
2. **Basic**: Query → Router → Best Agent → Response  
3. **Collaborative**: Query → Agent 1 → Delegates to Agent 2 → Agent 3 → Combined Response

## 🎛️ Configuration Options

### Database Settings
```bash
DATABASE_HOST=localhost        # Your database host
DATABASE_PORT=5432            # Database port (default: 5432)
DATABASE_NAME=northwind       # Database name
DATABASE_USER=your_user       # Database username
DATABASE_PASSWORD=your_pass   # Database password
```

### OpenAI Settings
```bash
OPENAI_API_KEY=sk-...         # Your OpenAI API key
OPENAI_MODEL=gpt-4           # Model to use (gpt-4, gpt-3.5-turbo)
OPENAI_TEMPERATURE=0.0       # Response randomness (0.0-1.0)
```

## 🧪 Testing Your Setup

### Run the Test Suite
```bash
# All tests
pytest

# Quick smoke test
pytest tests/unit/test_config.py -v

# Test specific functionality
pytest tests/integration/ -v
```

### Manual Testing
```bash
# Test configuration
python -c "
from data_pipeline_agents.config import get_settings
settings = get_settings()
print(f'✅ Using model: {settings.openai.model}')
print(f'✅ Database: {settings.database.host}:{settings.database.port}')
"

# Test database connection
python -c "
from data_pipeline_agents.config.database import get_db_connection
conn = get_db_connection()
print('✅ Database connected successfully' if conn else '❌ Database connection failed')
"
```

## 🔧 Troubleshooting Setup

### Common Issues

**"ImportError: No module named 'data_pipeline_agents'"**
```bash
# Make sure you installed in editable mode
pip install -e .

# Verify installation
pip show data-pipeline-agents
```

**"No OpenAI API key found"**
```bash
# Check your .env file exists and has the right content
cat .env | grep OPENAI_API_KEY

# Verify the environment variable is loaded
python -c "import os; print('Key found' if os.getenv('OPENAI_API_KEY') else 'Key missing')"
```

**"Database connection failed"**
```bash
# Check database is running
pg_isready -h localhost -p 5432

# Test connection manually
psql -h localhost -U your_user -d northwind
```

**"Web interface won't start"**
```bash
# Try different port
python modern_web_interface.py  # Uses port 8502 by default

# Or manually specify port
streamlit run src/data_pipeline_agents/web/app.py --server.port 8503
```

### Getting Help

1. **Check logs**: Most commands will show detailed error messages
2. **Review documentation**: Check `docs/CLAUDE.md` for technical details
3. **Test components**: Use the debug commands above to isolate issues
4. **Check examples**: Look at `tests/` for working examples

## 🎯 Next Steps

Once you have the system running:

1. **Explore the Web Interface**: Try different agents and see their capabilities
2. **Run Example Queries**: Use the examples above to understand each agent
3. **Try Collaborative Workflows**: See how agents work together on complex tasks
4. **Review the Documentation**: Check `docs/` for detailed technical information
5. **Examine the Code**: Look at `src/data_pipeline_agents/` to understand the architecture

## 🚀 Ready to Go!

You now have a powerful multi-agent data pipeline system at your fingertips. The system can:

- ✅ **Analyze** your data with SQL and visualizations
- ✅ **Engineer** data pipelines and quality assessments  
- ✅ **Build** machine learning models and predictions
- ✅ **Collaborate** between agents for complex workflows
- ✅ **Scale** with your growing data needs

Start with simple queries and work your way up to complex collaborative workflows. Happy data processing! 🎉