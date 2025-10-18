"""
Advanced chart creation tools with multiple visualization types.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import os
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def create_line_chart(query: str, title: str, x_label: str, y_label: str, file_path: str, interactive: bool = True) -> str:
    """
    Creates a line chart from SQL query results, useful for time series and trend analysis.
    
    Args:
        query: SQL query that returns two columns (x-axis, y-axis)
        title: Chart title
        x_label: X-axis label
        y_label: Y-axis label
        file_path: Path to save the chart
        interactive: If True, creates interactive Plotly chart; if False, static matplotlib
        
    Returns:
        Success message with file path or error message
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        df = pd.read_sql_query(query, conn)
        if len(df.columns) != 2:
            return "Error: The query must return exactly two columns."
        
        x_col, y_col = df.columns[0], df.columns[1]
        
        if interactive:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df[x_col], 
                y=df[y_col],
                mode='lines+markers',
                name=y_label,
                line=dict(width=3),
                marker=dict(size=8)
            ))
            
            fig.update_layout(
                title=title,
                xaxis_title=x_label,
                yaxis_title=y_label,
                template="plotly_white",
                hovermode='x unified'
            )
            
            abs_file_path = os.path.abspath(file_path.replace('.png', '.html'))
            fig.write_html(abs_file_path)
        else:
            plt.figure(figsize=(12, 6))
            plt.plot(df[x_col], df[y_col], marker='o', linewidth=2, markersize=6)
            plt.title(title, fontsize=16, fontweight='bold')
            plt.xlabel(x_label, fontsize=12)
            plt.ylabel(y_label, fontsize=12)
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            abs_file_path = os.path.abspath(file_path)
            plt.savefig(abs_file_path, dpi=300, bbox_inches='tight')
            plt.close()
        
        conn.close()
        return f"Line chart saved to {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating line chart: {e}"


@tool  
def create_pie_chart(query: str, title: str, file_path: str, interactive: bool = True) -> str:
    """
    Creates a pie chart from SQL query results, useful for showing proportions and market share.
    
    Args:
        query: SQL query that returns two columns (labels, values)
        title: Chart title
        file_path: Path to save the chart
        interactive: If True, creates interactive Plotly chart; if False, static matplotlib
        
    Returns:
        Success message with file path or error message
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        df = pd.read_sql_query(query, conn)
        if len(df.columns) != 2:
            return "Error: The query must return exactly two columns (labels, values)."
        
        labels_col, values_col = df.columns[0], df.columns[1]
        
        if interactive:
            fig = go.Figure(data=[go.Pie(
                labels=df[labels_col], 
                values=df[values_col],
                hole=0.3,  # Creates a donut chart
                textinfo='label+percent',
                textposition='outside'
            )])
            
            fig.update_layout(
                title=title,
                template="plotly_white",
                showlegend=True
            )
            
            abs_file_path = os.path.abspath(file_path.replace('.png', '.html'))
            fig.write_html(abs_file_path)
        else:
            plt.figure(figsize=(10, 8))
            plt.pie(df[values_col], labels=df[labels_col], autopct='%1.1f%%', startangle=90)
            plt.title(title, fontsize=16, fontweight='bold')
            plt.axis('equal')
            
            abs_file_path = os.path.abspath(file_path)
            plt.savefig(abs_file_path, dpi=300, bbox_inches='tight')
            plt.close()
        
        conn.close()
        return f"Pie chart saved to {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating pie chart: {e}"


@tool
def create_scatter_plot(query: str, title: str, x_label: str, y_label: str, file_path: str, interactive: bool = True) -> str:
    """
    Creates a scatter plot from SQL query results, useful for correlation analysis.
    
    Args:
        query: SQL query that returns two or three columns (x, y, optional: size/color)
        title: Chart title
        x_label: X-axis label
        y_label: Y-axis label
        file_path: Path to save the chart
        interactive: If True, creates interactive Plotly chart; if False, static matplotlib
        
    Returns:
        Success message with file path or error message
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        df = pd.read_sql_query(query, conn)
        if len(df.columns) < 2:
            return "Error: The query must return at least two columns (x, y)."
        
        x_col, y_col = df.columns[0], df.columns[1]
        size_col = df.columns[2] if len(df.columns) > 2 else None
        
        if interactive:
            fig = go.Figure()
            
            if size_col:
                fig.add_trace(go.Scatter(
                    x=df[x_col],
                    y=df[y_col],
                    mode='markers',
                    marker=dict(
                        size=df[size_col],
                        sizemode='diameter',
                        sizeref=2.*max(df[size_col])/(40.**2),
                        sizemin=4,
                        opacity=0.7
                    ),
                    text=df[size_col],
                    name='Data Points'
                ))
            else:
                fig.add_trace(go.Scatter(
                    x=df[x_col],
                    y=df[y_col],
                    mode='markers',
                    marker=dict(size=10, opacity=0.7),
                    name='Data Points'
                ))
            
            fig.update_layout(
                title=title,
                xaxis_title=x_label,
                yaxis_title=y_label,
                template="plotly_white"
            )
            
            abs_file_path = os.path.abspath(file_path.replace('.png', '.html'))
            fig.write_html(abs_file_path)
        else:
            plt.figure(figsize=(10, 6))
            if size_col:
                plt.scatter(df[x_col], df[y_col], s=df[size_col]*10, alpha=0.7)
            else:
                plt.scatter(df[x_col], df[y_col], alpha=0.7)
            
            plt.title(title, fontsize=16, fontweight='bold')
            plt.xlabel(x_label, fontsize=12)
            plt.ylabel(y_label, fontsize=12)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            abs_file_path = os.path.abspath(file_path)
            plt.savefig(abs_file_path, dpi=300, bbox_inches='tight')
            plt.close()
        
        conn.close()
        return f"Scatter plot saved to {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating scatter plot: {e}"


@tool
def create_heatmap(query: str, title: str, file_path: str, interactive: bool = True) -> str:
    """
    Creates a heatmap from SQL query results, useful for correlation matrices and pattern analysis.
    
    Args:
        query: SQL query that returns data suitable for heatmap (pivot table format)
        title: Chart title
        file_path: Path to save the chart
        interactive: If True, creates interactive Plotly chart; if False, static matplotlib
        
    Returns:
        Success message with file path or error message
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        df = pd.read_sql_query(query, conn)
        
        # If more than 2 columns, assume first column is index, rest are values
        if len(df.columns) > 2:
            df_pivot = df.set_index(df.columns[0])
        else:
            return "Error: Heatmap requires at least 3 columns or correlation data."
        
        if interactive:
            fig = go.Figure(data=go.Heatmap(
                z=df_pivot.values,
                x=df_pivot.columns,
                y=df_pivot.index,
                colorscale='RdYlBu_r',
                text=df_pivot.values,
                texttemplate="%{text:.2f}",
                textfont={"size": 10}
            ))
            
            fig.update_layout(
                title=title,
                template="plotly_white"
            )
            
            abs_file_path = os.path.abspath(file_path.replace('.png', '.html'))
            fig.write_html(abs_file_path)
        else:
            plt.figure(figsize=(12, 8))
            sns.heatmap(df_pivot, annot=True, cmap='RdYlBu_r', center=0, fmt='.2f')
            plt.title(title, fontsize=16, fontweight='bold')
            plt.tight_layout()
            
            abs_file_path = os.path.abspath(file_path)
            plt.savefig(abs_file_path, dpi=300, bbox_inches='tight')
            plt.close()
        
        conn.close()
        return f"Heatmap saved to {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating heatmap: {e}"


@tool
def create_multi_series_chart(query: str, chart_type: str, title: str, x_label: str, y_label: str, file_path: str) -> str:
    """
    Creates multi-series charts for comparing multiple data series.
    
    Args:
        query: SQL query that returns multiple columns (first column for x-axis, rest for series)
        chart_type: Type of chart ('line', 'bar', 'area')
        title: Chart title
        x_label: X-axis label
        y_label: Y-axis label
        file_path: Path to save the chart
        
    Returns:
        Success message with file path or error message
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        df = pd.read_sql_query(query, conn)
        if len(df.columns) < 2:
            return "Error: Query must return at least 2 columns."
        
        x_col = df.columns[0]
        series_cols = df.columns[1:]
        
        fig = go.Figure()
        
        for col in series_cols:
            if chart_type == 'line':
                fig.add_trace(go.Scatter(
                    x=df[x_col], y=df[col], 
                    mode='lines+markers', name=col
                ))
            elif chart_type == 'bar':
                fig.add_trace(go.Bar(
                    x=df[x_col], y=df[col], name=col
                ))
            elif chart_type == 'area':
                fig.add_trace(go.Scatter(
                    x=df[x_col], y=df[col], 
                    mode='lines', fill='tonexty' if col != series_cols[0] else 'tozeroy',
                    name=col
                ))
        
        fig.update_layout(
            title=title,
            xaxis_title=x_label,
            yaxis_title=y_label,
            template="plotly_white",
            hovermode='x unified'
        )
        
        abs_file_path = os.path.abspath(file_path.replace('.png', '.html'))
        fig.write_html(abs_file_path)
        
        conn.close()
        return f"Multi-series {chart_type} chart saved to {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating multi-series chart: {e}"


@tool
def create_business_comparison_chart(metric_type: str, comparison_dimension: str, file_path: str) -> str:
    """
    Creates business-focused comparison charts for common metrics.
    
    Args:
        metric_type: Type of business metric ('revenue', 'customers', 'orders', 'products')
        comparison_dimension: Dimension to compare by ('time', 'geography', 'category', 'customer_tier')
        file_path: Path to save the chart
        
    Returns:
        Business comparison chart with insights
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Define queries based on metric and dimension
        queries = {
            ('revenue', 'time'): """
                SELECT DATE_TRUNC('month', order_date) as period,
                       SUM(total_amount) as revenue
                FROM raw_data.raw_orders 
                WHERE order_status NOT IN ('Cancelled', 'Returned')
                GROUP BY DATE_TRUNC('month', order_date)
                ORDER BY period
            """,
            ('revenue', 'geography'): """
                SELECT c.country_code,
                       SUM(o.total_amount) as revenue
                FROM raw_data.raw_customers c
                JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
                WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                GROUP BY c.country_code
                ORDER BY revenue DESC
                LIMIT 10
            """,
            ('customers', 'time'): """
                SELECT DATE_TRUNC('month', registration_date) as period,
                       COUNT(*) as new_customers
                FROM raw_data.raw_customers
                GROUP BY DATE_TRUNC('month', registration_date)
                ORDER BY period
            """,
            ('orders', 'category'): """
                SELECT p.category,
                       COUNT(DISTINCT o.order_id) as order_count,
                       SUM(od.line_total) as category_revenue
                FROM raw_data.raw_products p
                JOIN raw_data.raw_order_details od ON p.product_id = od.product_id
                JOIN raw_data.raw_orders o ON od.order_id = o.order_id
                WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                GROUP BY p.category
                ORDER BY order_count DESC
            """
        }
        
        query_key = (metric_type, comparison_dimension)
        if query_key not in queries:
            return f"Error: Unsupported combination - {metric_type} by {comparison_dimension}"
        
        df = pd.read_sql_query(queries[query_key], conn)
        
        if df.empty:
            return "Error: No data returned from query."
        
        # Create appropriate chart based on dimension
        fig = go.Figure()
        
        x_col, y_col = df.columns[0], df.columns[1]
        
        if comparison_dimension == 'time':
            fig.add_trace(go.Scatter(
                x=df[x_col], y=df[y_col],
                mode='lines+markers',
                line=dict(width=3),
                marker=dict(size=8),
                name=f'{metric_type.title()} Trend'
            ))
        else:
            fig.add_trace(go.Bar(
                x=df[x_col], y=df[y_col],
                name=f'{metric_type.title()} by {comparison_dimension.title()}'
            ))
        
        title = f"{metric_type.title()} Analysis by {comparison_dimension.title()}"
        fig.update_layout(
            title=title,
            xaxis_title=comparison_dimension.title(),
            yaxis_title=metric_type.title(),
            template="plotly_white"
        )
        
        abs_file_path = os.path.abspath(file_path.replace('.png', '.html'))
        fig.write_html(abs_file_path)
        
        conn.close()
        return f"Business comparison chart saved to {abs_file_path}"
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating business comparison chart: {e}"