"""
Interactive dashboard creation tools using Plotly.
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.offline as pyo
import os
from datetime import datetime
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def create_interactive_dashboard(queries_config: str, dashboard_title: str, output_file: str) -> str:
    """
    Creates an interactive dashboard with multiple visualizations.
    queries_config should be JSON with chart definitions.
    Example: '[{"type": "bar", "query": "SELECT country, COUNT(*) FROM customers GROUP BY country", "title": "Customers by Country"}, 
              {"type": "line", "query": "SELECT order_date, SUM(total_amount) FROM orders GROUP BY order_date ORDER BY order_date", "title": "Revenue Trend"}]'
    
    Args:
        queries_config: JSON string with chart configurations
        dashboard_title: Title for the dashboard
        output_file: HTML file path to save the dashboard
        
    Returns:
        Success message with dashboard file path or error message
    """
    try:
        import json
        charts_config = json.loads(queries_config)
        
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Calculate subplot layout
        num_charts = len(charts_config)
        cols = 2
        rows = (num_charts + 1) // 2
        
        # Create subplots
        subplot_titles = [chart.get('title', f'Chart {i+1}') for i, chart in enumerate(charts_config)]
        fig = make_subplots(
            rows=rows, 
            cols=cols,
            subplot_titles=subplot_titles,
            specs=[[{"secondary_y": True} for _ in range(cols)] for _ in range(rows)]
        )
        
        for i, chart_config in enumerate(charts_config):
            row = (i // cols) + 1
            col = (i % cols) + 1
            
            # Execute query
            df = pd.read_sql_query(chart_config['query'], conn)
            
            chart_type = chart_config.get('type', 'bar')
            
            if chart_type == 'bar':
                fig.add_trace(
                    go.Bar(x=df.iloc[:, 0], y=df.iloc[:, 1], name=chart_config.get('title', 'Bar Chart')),
                    row=row, col=col
                )
            elif chart_type == 'line':
                fig.add_trace(
                    go.Scatter(x=df.iloc[:, 0], y=df.iloc[:, 1], mode='lines+markers', name=chart_config.get('title', 'Line Chart')),
                    row=row, col=col
                )
            elif chart_type == 'pie':
                fig.add_trace(
                    go.Pie(labels=df.iloc[:, 0], values=df.iloc[:, 1], name=chart_config.get('title', 'Pie Chart')),
                    row=row, col=col
                )
            elif chart_type == 'scatter':
                fig.add_trace(
                    go.Scatter(x=df.iloc[:, 0], y=df.iloc[:, 1], mode='markers', name=chart_config.get('title', 'Scatter Plot')),
                    row=row, col=col
                )
        
        # Update layout
        fig.update_layout(
            title=dashboard_title,
            height=400 * rows,
            showlegend=True,
            template="plotly_white"
        )
        
        # Save to HTML
        abs_file_path = os.path.abspath(output_file)
        fig.write_html(abs_file_path)
        
        conn.close()
        
        if os.path.exists(abs_file_path):
            return f"Interactive dashboard created: {abs_file_path}. Open in browser to view interactive features."
        else:
            return f"Error: Dashboard file not created at {abs_file_path}"
            
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating interactive dashboard: {e}"


@tool
def create_business_metrics_dashboard(date_range: str, output_file: str) -> str:
    """
    Creates a comprehensive business metrics dashboard with key KPIs.
    
    Args:
        date_range: Date range filter (e.g., 'last_30_days', 'last_quarter', 'last_year')
        output_file: HTML file path to save the dashboard
        
    Returns:
        Success message with dashboard file path
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Define date filter based on range
        date_filters = {
            'last_30_days': "AND order_date >= CURRENT_DATE - INTERVAL '30 days'",
            'last_quarter': "AND order_date >= CURRENT_DATE - INTERVAL '3 months'",
            'last_year': "AND order_date >= CURRENT_DATE - INTERVAL '1 year'",
            'all_time': ""
        }
        
        date_filter = date_filters.get(date_range, "")
        
        # Create subplots for business metrics
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=[
                'Revenue Trend', 'Top Customers', 
                'Product Categories', 'Order Volume',
                'Customer Geography', 'Average Order Value'
            ],
            specs=[
                [{"secondary_y": True}, {"type": "bar"}],
                [{"type": "pie"}, {"secondary_y": True}],
                [{"type": "bar"}, {"secondary_y": True}]
            ]
        )
        
        # 1. Revenue Trend
        revenue_query = f"""
            SELECT DATE_TRUNC('month', order_date) as month, 
                   SUM(total_amount) as revenue
            FROM raw_data.raw_orders 
            WHERE order_status NOT IN ('Cancelled', 'Returned') {date_filter}
            GROUP BY DATE_TRUNC('month', order_date)
            ORDER BY month
        """
        revenue_df = pd.read_sql_query(revenue_query, conn)
        if not revenue_df.empty:
            fig.add_trace(
                go.Scatter(x=revenue_df['month'], y=revenue_df['revenue'], 
                          mode='lines+markers', name='Revenue'),
                row=1, col=1
            )
        
        # 2. Top Customers
        customers_query = f"""
            SELECT c.first_name || ' ' || c.last_name as customer_name,
                   SUM(o.total_amount) as total_spent
            FROM raw_data.raw_customers c
            JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
            WHERE o.order_status NOT IN ('Cancelled', 'Returned') {date_filter}
            GROUP BY c.customer_id, customer_name
            ORDER BY total_spent DESC
            LIMIT 10
        """
        customers_df = pd.read_sql_query(customers_query, conn)
        if not customers_df.empty:
            fig.add_trace(
                go.Bar(x=customers_df['total_spent'], y=customers_df['customer_name'], 
                       orientation='h', name='Top Customers'),
                row=1, col=2
            )
        
        # 3. Product Categories
        categories_query = f"""
            SELECT p.category, 
                   SUM(od.line_total) as category_revenue
            FROM raw_data.raw_products p
            JOIN raw_data.raw_order_details od ON p.product_id = od.product_id
            JOIN raw_data.raw_orders o ON od.order_id = o.order_id
            WHERE o.order_status NOT IN ('Cancelled', 'Returned') {date_filter}
            GROUP BY p.category
            ORDER BY category_revenue DESC
        """
        categories_df = pd.read_sql_query(categories_query, conn)
        if not categories_df.empty:
            fig.add_trace(
                go.Pie(labels=categories_df['category'], values=categories_df['category_revenue'], 
                       name='Categories'),
                row=2, col=1
            )
        
        # 4. Order Volume
        volume_query = f"""
            SELECT DATE_TRUNC('week', order_date) as week,
                   COUNT(*) as order_count
            FROM raw_data.raw_orders
            WHERE order_status NOT IN ('Cancelled', 'Returned') {date_filter}
            GROUP BY DATE_TRUNC('week', order_date)
            ORDER BY week
        """
        volume_df = pd.read_sql_query(volume_query, conn)
        if not volume_df.empty:
            fig.add_trace(
                go.Scatter(x=volume_df['week'], y=volume_df['order_count'],
                          mode='lines+markers', name='Order Volume'),
                row=2, col=2
            )
        
        # 5. Customer Geography
        geo_query = f"""
            SELECT c.country_code, COUNT(DISTINCT c.customer_id) as customer_count
            FROM raw_data.raw_customers c
            JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
            WHERE o.order_status NOT IN ('Cancelled', 'Returned') {date_filter}
            GROUP BY c.country_code
            ORDER BY customer_count DESC
            LIMIT 10
        """
        geo_df = pd.read_sql_query(geo_query, conn)
        if not geo_df.empty:
            fig.add_trace(
                go.Bar(x=geo_df['country_code'], y=geo_df['customer_count'], 
                       name='Customer Geography'),
                row=3, col=1
            )
        
        # 6. Average Order Value
        aov_query = f"""
            SELECT DATE_TRUNC('month', order_date) as month,
                   AVG(total_amount) as avg_order_value
            FROM raw_data.raw_orders
            WHERE order_status NOT IN ('Cancelled', 'Returned') {date_filter}
            GROUP BY DATE_TRUNC('month', order_date)
            ORDER BY month
        """
        aov_df = pd.read_sql_query(aov_query, conn)
        if not aov_df.empty:
            fig.add_trace(
                go.Scatter(x=aov_df['month'], y=aov_df['avg_order_value'],
                          mode='lines+markers', name='AOV'),
                row=3, col=2
            )
        
        # Update layout
        fig.update_layout(
            title=f"Business Metrics Dashboard - {date_range.replace('_', ' ').title()}",
            height=1200,
            showlegend=True,
            template="plotly_white"
        )
        
        # Save to HTML
        abs_file_path = os.path.abspath(output_file)
        fig.write_html(abs_file_path)
        
        conn.close()
        
        return f"Business metrics dashboard created: {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating business metrics dashboard: {e}"


@tool
def create_executive_summary_dashboard(output_file: str) -> str:
    """
    Creates an executive summary dashboard with high-level KPIs and insights.
    
    Args:
        output_file: HTML file path to save the dashboard
        
    Returns:
        Executive dashboard with key business metrics
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Calculate key metrics
        metrics = {}
        
        # Total Revenue
        revenue_query = """
            SELECT SUM(total_amount) as total_revenue,
                   COUNT(DISTINCT customer_id) as total_customers,
                   COUNT(*) as total_orders,
                   AVG(total_amount) as avg_order_value
            FROM raw_data.raw_orders
            WHERE order_status NOT IN ('Cancelled', 'Returned')
        """
        metrics_df = pd.read_sql_query(revenue_query, conn)
        if not metrics_df.empty:
            metrics.update(metrics_df.iloc[0].to_dict())
        
        # Create dashboard
        fig = go.Figure()
        
        # Add KPI indicators
        fig.add_trace(go.Indicator(
            mode="number+delta",
            value=metrics.get('total_revenue', 0),
            title={"text": "Total Revenue"},
            number={'prefix': "$", 'valueformat': ",.0f"},
            domain={'x': [0, 0.25], 'y': [0.7, 1]}
        ))
        
        fig.add_trace(go.Indicator(
            mode="number",
            value=metrics.get('total_customers', 0),
            title={"text": "Total Customers"},
            number={'valueformat': ",.0f"},
            domain={'x': [0.25, 0.5], 'y': [0.7, 1]}
        ))
        
        fig.add_trace(go.Indicator(
            mode="number",
            value=metrics.get('total_orders', 0),
            title={"text": "Total Orders"},
            number={'valueformat': ",.0f"},
            domain={'x': [0.5, 0.75], 'y': [0.7, 1]}
        ))
        
        fig.add_trace(go.Indicator(
            mode="number",
            value=metrics.get('avg_order_value', 0),
            title={"text": "Avg Order Value"},
            number={'prefix': "$", 'valueformat': ",.2f"},
            domain={'x': [0.75, 1], 'y': [0.7, 1]}
        ))
        
        # Revenue trend
        trend_query = """
            SELECT DATE_TRUNC('month', order_date) as month,
                   SUM(total_amount) as revenue
            FROM raw_data.raw_orders
            WHERE order_status NOT IN ('Cancelled', 'Returned')
            GROUP BY DATE_TRUNC('month', order_date)
            ORDER BY month
        """
        trend_df = pd.read_sql_query(trend_query, conn)
        if not trend_df.empty:
            fig.add_trace(go.Scatter(
                x=trend_df['month'], 
                y=trend_df['revenue'],
                mode='lines+markers',
                name='Revenue Trend',
                yaxis='y2'
            ))
        
        # Update layout
        fig.update_layout(
            title="Executive Summary Dashboard",
            height=600,
            yaxis2=dict(domain=[0, 0.6], title="Revenue"),
            template="plotly_white",
            annotations=[
                dict(text="Key Performance Indicators", x=0.5, y=0.95, 
                     xref="paper", yref="paper", showarrow=False, 
                     font=dict(size=16, color="black"))
            ]
        )
        
        # Save to HTML
        abs_file_path = os.path.abspath(output_file)
        fig.write_html(abs_file_path)
        
        conn.close()
        
        return f"Executive summary dashboard created: {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating executive summary dashboard: {e}"