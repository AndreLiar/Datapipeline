# 🎯 Examples & Use Cases

Real-world examples showing how to use the Data Pipeline Agents system for various data tasks.

## 📊 Data Analysis Examples

### Business Intelligence Dashboard

```bash
# Web Interface
# Navigate to Data Analyst page and try:
"Create a comprehensive sales analysis with charts showing:
- Monthly revenue trends
- Top 10 products by sales  
- Customer distribution by region
- Order patterns by day of week"
```

```python
# Programmatic approach
from data_pipeline_agents.agents import AgentRegistry

analyst = AgentRegistry.get_agent("DataAnalyst")

# Generate multiple visualizations
queries = [
    "Show monthly sales trends for the last year",
    "Create a bar chart of top 10 products by revenue", 
    "Display customer distribution by country",
    "Analyze order patterns by day of the week"
]

results = []
for query in queries:
    result = analyst.invoke({"input": query})
    results.append(result["output"])
```

### Customer Segmentation Analysis

```bash
# Collaborative workflow that combines multiple agents
data-pipeline-agents --collaborative "Analyze our customer base to identify distinct segments:
1. First assess the data quality of customer and order tables
2. Perform exploratory data analysis on customer purchasing patterns  
3. Build a clustering model to segment customers
4. Create an interactive dashboard showing the segments"
```

### Sales Performance Report

```python
# Using Simple Router for direct analysis
from data_pipeline_agents.workflows import SimpleRouter

router = SimpleRouter()

# Comprehensive sales analysis
query = """
Generate a sales performance report including:
- Total revenue and order count
- Average order value trends
- Top performing products and categories
- Customer acquisition and retention metrics
- Geographic performance breakdown
"""

result = router.execute_query(query)
print(result["output"])
```

## 🔧 Data Engineering Examples

### Data Quality Assessment

```bash
# Assess quality across multiple tables
data-pipeline-agents "Perform a comprehensive data quality assessment on our main tables:
- Check for missing values, duplicates, and outliers
- Validate data types and constraints
- Identify any data inconsistencies
- Provide recommendations for data cleanup"
```

```python
# Programmatic data quality check
from data_pipeline_agents.tools.engineering.quality import assess_data_quality

tables = ["customers", "orders", "products", "order_details"]
quality_reports = {}

for table in tables:
    report = assess_data_quality(table)
    quality_reports[table] = report
    print(f"Quality report for {table}:\n{report}\n")
```

### ETL Pipeline Creation

```bash
# Create automated data pipeline
"Create a data pipeline for our order processing:
1. Extract data from raw_orders table
2. Clean and validate the data (remove nulls, fix formatting)
3. Transform data (calculate totals, add derived fields)
4. Load into clean_orders table
5. Set up monitoring for the pipeline"
```

```python
# Custom ETL pipeline
from data_pipeline_agents.tools.engineering.pipelines import create_data_pipeline

pipeline_config = {
    "source": "raw_orders",
    "target": "clean_orders", 
    "steps": [
        "remove_nulls",
        "deduplicate", 
        "validate_dates",
        "calculate_totals",
        "standardize_formats"
    ]
}

result = create_data_pipeline(
    source_table="raw_orders",
    target_table="clean_orders", 
    pipeline_config=str(pipeline_config)
)
```

### Database Optimization

```bash
# Performance optimization workflow
"Optimize our database performance:
1. Analyze query performance on main tables
2. Identify slow queries and bottlenecks
3. Suggest and create appropriate indexes
4. Optimize table structures
5. Set up performance monitoring"
```

## 🧪 Data Science Examples

### Predictive Analytics

```bash
# Build prediction models
data-pipeline-agents --collaborative "Build a comprehensive customer analytics solution:
1. Analyze customer purchase history and behavior patterns
2. Build a model to predict customer lifetime value
3. Create a churn prediction model
4. Generate customer recommendations
5. Build an executive dashboard with key insights"
```

```python
# Customer churn prediction
from data_pipeline_agents.tools.analytics.ml_models import build_advanced_ml_model

# Build churn model
churn_model = build_advanced_ml_model(
    table_name="customer_features",
    target_column="churned",
    model_config='''{
        "algorithms": ["random_forest", "xgboost", "logistic_regression"],
        "validation": "cross_validation", 
        "feature_selection": true,
        "hyperparameter_tuning": true
    }'''
)

print("Churn Model Results:", churn_model)
```

### Advanced Analytics Dashboard

```python
# Interactive dashboard creation
from data_pipeline_agents.tools.analytics.dashboards import create_interactive_dashboard

dashboard_config = {
    "title": "Customer Analytics Dashboard",
    "data_source": "customer_analytics_view",
    "charts": [
        {"type": "scatter", "x": "recency", "y": "frequency", "color": "segment"},
        {"type": "bar", "x": "segment", "y": "avg_order_value"},
        {"type": "line", "x": "month", "y": "revenue", "group": "segment"},
        {"type": "heatmap", "data": "correlation_matrix"}
    ]
}

dashboard = create_interactive_dashboard(
    dashboard_title="Customer Analytics",
    data_source="customer_analytics",
    chart_config=str(dashboard_config)
)
```

### Statistical Analysis

```bash
# Advanced statistical analysis
"Perform statistical analysis on our sales data:
1. Test if sales differ significantly between regions
2. Analyze correlation between customer demographics and purchase behavior
3. Identify seasonal trends and patterns
4. Perform hypothesis testing on marketing campaign effectiveness
5. Generate statistical summary report"
```

## 🤝 Collaborative Workflows

### End-to-End Data Science Project

```bash
# Complete data science workflow
data-pipeline-agents --collaborative "Execute a complete data science project:

Phase 1 (Data Engineer): 
- Assess data quality of customer and transaction tables
- Clean and prepare the data
- Create analytics-ready datasets

Phase 2 (Data Analyst):
- Perform exploratory data analysis
- Identify key patterns and insights
- Create initial visualizations

Phase 3 (Data Scientist):
- Build predictive models for customer behavior
- Perform clustering analysis
- Create recommendation engine

Phase 4 (Integration):
- Combine all insights into executive dashboard
- Document findings and recommendations
- Set up monitoring and alerts"
```

### Business Problem Solving

```python
# Solving a specific business problem
from data_pipeline_agents.workflows import CollaborativeWorkflow

workflow = CollaborativeWorkflow()

business_problem = """
Our company wants to improve customer retention. Help us:

1. Analyze current customer churn patterns
2. Identify the main factors contributing to churn  
3. Build a model to predict which customers are at risk
4. Recommend specific actions to reduce churn
5. Create a monitoring system to track improvements
"""

result = workflow.execute(business_problem)

# Process results
for step in result["results"]:
    print(f"Step {step['step']} - {step['agent']}:")
    print(step['content'])
    print("-" * 50)
```

## 🎛️ Integration Examples

### Automated Reporting

```python
# Automated daily reports
import schedule
from data_pipeline_agents.workflows import SimpleRouter

def generate_daily_report():
    router = SimpleRouter()
    
    report_query = """
    Generate today's business summary:
    - Yesterday's sales performance vs previous day
    - New customer acquisitions
    - Top performing products
    - Any data quality issues detected
    - Key metrics dashboard
    """
    
    result = router.execute_query(report_query)
    
    # Save report
    with open(f"daily_report_{datetime.now().strftime('%Y%m%d')}.txt", "w") as f:
        f.write(result["output"])
    
    print("Daily report generated")

# Schedule daily at 9 AM
schedule.every().day.at("09:00").do(generate_daily_report)
```

### API Integration

```python
# Flask API wrapper
from flask import Flask, request, jsonify
from data_pipeline_agents.workflows import CollaborativeWorkflow

app = Flask(__name__)
workflow = CollaborativeWorkflow()

@app.route("/analyze", methods=["POST"])
def analyze_data():
    query = request.json.get("query")
    
    try:
        result = workflow.execute(query)
        return jsonify({
            "success": True,
            "results": result["results"]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route("/quick-query", methods=["POST"]) 
def quick_query():
    from data_pipeline_agents.workflows import SimpleRouter
    
    router = SimpleRouter()
    query = request.json.get("query")
    
    result = router.execute_query(query)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
```

### Jupyter Notebook Integration

```python
# In Jupyter Notebook
import pandas as pd
import matplotlib.pyplot as plt
from data_pipeline_agents.agents import AgentRegistry

# Get agents
analyst = AgentRegistry.get_agent("DataAnalyst")
scientist = AgentRegistry.get_agent("DataScientist")

# Analysis workflow
print("1. Getting sales overview...")
sales_overview = analyst.invoke({
    "input": "Provide sales summary for last quarter with key metrics"
})

print("2. Building predictive model...")
prediction_model = scientist.invoke({
    "input": "Build a sales forecasting model using historical data"
})

print("3. Creating visualizations...")
visualization = analyst.invoke({
    "input": "Create charts showing sales trends and predictions"
})

# Display results in notebook
from IPython.display import display, Markdown

display(Markdown("## Sales Analysis Results"))
display(Markdown(sales_overview["output"]))
display(Markdown("## Predictive Model Results"))  
display(Markdown(prediction_model["output"]))
```

## 🎯 Industry-Specific Examples

### E-commerce Analytics

```bash
# E-commerce specific analysis
"Analyze our e-commerce performance:
1. Customer acquisition funnel analysis
2. Product recommendation effectiveness
3. Cart abandonment patterns
4. Customer lifetime value by segment
5. Seasonal demand forecasting
6. Inventory optimization recommendations"
```

### Financial Services

```bash
# Financial data analysis
"Perform financial risk analysis:
1. Customer credit risk assessment
2. Transaction fraud detection patterns
3. Portfolio performance analysis
4. Regulatory compliance reporting
5. Market trend analysis and predictions"
```

### Healthcare Analytics

```bash
# Healthcare data insights
"Analyze healthcare operations data:
1. Patient flow and capacity optimization
2. Treatment outcome analysis
3. Resource utilization patterns
4. Quality metrics and compliance
5. Predictive models for patient readmission"
```

## 🔄 Workflow Patterns

### Data Exploration Pattern

```python
# Standard data exploration workflow
queries = [
    "What tables do we have and what's their structure?",
    "What's the data quality like across our main tables?", 
    "What are the key patterns in our customer data?",
    "What insights can we derive from order patterns?",
    "What predictive models would be most valuable?"
]

for i, query in enumerate(queries, 1):
    print(f"\n=== Step {i}: {query} ===")
    result = router.execute_query(query)
    print(result["output"])
```

### Model Development Pattern

```python
# ML model development workflow
steps = [
    "Perform exploratory data analysis on customer behavior",
    "Assess data quality and clean the dataset",
    "Build and validate predictive models for customer churn", 
    "Create feature importance analysis and model interpretation",
    "Deploy model insights in an interactive dashboard"
]

workflow = CollaborativeWorkflow()
query = " → ".join(steps)
result = workflow.execute(query)
```

## 🚀 Advanced Use Cases

### Real-time Analytics

```python
# Real-time monitoring setup
def setup_realtime_monitoring():
    from data_pipeline_agents.tools.engineering.monitoring import monitor_data_changes
    
    # Set up monitoring for key tables
    tables_to_monitor = ["orders", "customers", "products"]
    
    for table in tables_to_monitor:
        config = {
            "row_count_threshold": 1000,
            "null_percentage_threshold": 5,
            "freshness_threshold_hours": 1
        }
        
        result = monitor_data_changes(table, str(config))
        print(f"Monitoring setup for {table}: {result}")

setup_realtime_monitoring()
```

### Custom Agent Development

```python
# Create domain-specific agent
from data_pipeline_agents.agents.base_agent import BaseAgent
from langchain.tools import tool

@tool
def marketing_roi_analysis(campaign_data: str) -> str:
    """Analyze marketing campaign ROI and performance metrics."""
    # Custom marketing analysis logic
    return "Marketing ROI analysis completed"

class MarketingAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="MarketingAgent",
            description="Specialized agent for marketing analytics and campaign optimization"
        )
        # Add marketing-specific tools
        self.tools.append(marketing_roi_analysis)

# Register and use custom agent
from data_pipeline_agents.agents.registry import AgentRegistry
AgentRegistry.register_agent("MarketingAgent", MarketingAgent)
```

These examples demonstrate the flexibility and power of the Data Pipeline Agents system. You can combine, modify, and extend these patterns to solve your specific data challenges.

## 💡 Tips for Success

1. **Start Simple**: Begin with basic queries and gradually build complexity
2. **Use Collaborative Mode**: For complex problems, let multiple agents work together
3. **Iterate**: Refine your queries based on initial results
4. **Combine Approaches**: Use both web interface and programmatic access
5. **Monitor Performance**: Set up monitoring for production workflows
6. **Document Patterns**: Save successful query patterns for reuse

Happy data analysis! 🎉