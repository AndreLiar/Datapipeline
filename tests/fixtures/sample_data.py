"""
Sample data for testing.
"""

# Sample database queries and responses
SAMPLE_QUERIES = {
    "customers": "SELECT customer_id, company_name FROM customers LIMIT 10",
    "orders": "SELECT order_id, customer_id, order_date FROM orders LIMIT 10",
    "products": "SELECT product_id, product_name, unit_price FROM products LIMIT 10"
}

SAMPLE_QUERY_RESULTS = {
    "customers": [
        (1, "Alfreds Futterkiste"),
        (2, "Ana Trujillo Emparedados"),
        (3, "Antonio Moreno Taquería")
    ],
    "orders": [
        (10248, 90, "1996-07-04"),
        (10249, 81, "1996-07-05"),
        (10250, 34, "1996-07-08")
    ],
    "products": [
        (1, "Chai", 18.00),
        (2, "Chang", 19.00),
        (3, "Aniseed Syrup", 10.00)
    ]
}

# Sample agent queries
SAMPLE_AGENT_QUERIES = {
    "data_analyst": [
        "Show me the top 10 customers by revenue",
        "Create a chart of monthly sales",
        "What are the most popular products?"
    ],
    "data_engineer": [
        "Check data quality of the orders table",
        "Create a backup of customer data",
        "Optimize the products table performance"
    ],
    "data_scientist": [
        "Perform clustering analysis on customers",
        "Build a sales prediction model",
        "Generate an EDA report for orders"
    ]
}

# Sample responses
SAMPLE_AGENT_RESPONSES = {
    "data_analyst": "Analysis complete. Found 1,234 customers with total revenue of $5.6M.",
    "data_engineer": "Data quality assessment complete. Found 2 data issues that need attention.",
    "data_scientist": "Clustering analysis identified 4 distinct customer segments based on purchasing behavior."
}

# Sample workflow results
SAMPLE_WORKFLOW_RESULTS = {
    "basic": {
        "query": "Show me customer data",
        "results": [
            {
                "agent": "DataAnalyst", 
                "content": "Here are the top customers by revenue...",
                "step": 1
            }
        ],
        "workflow_complete": True
    },
    "collaborative": {
        "query": "Analyze sales and build a prediction model",
        "results": [
            {
                "agent": "DataAnalyst",
                "content": "Sales analysis shows strong seasonal patterns...",
                "step": 1
            },
            {
                "agent": "DataScientist", 
                "content": "Built prediction model with 85% accuracy...",
                "step": 2
            }
        ],
        "workflow_complete": True
    }
}