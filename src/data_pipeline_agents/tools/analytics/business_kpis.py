"""
Business KPI calculation tools with pre-built metrics for ecommerce/retail.
"""

import pandas as pd
from datetime import datetime, timedelta
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def calculate_customer_acquisition_cost(start_date: str, end_date: str) -> str:
    """
    Calculates Customer Acquisition Cost (CAC) for a given period.
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        
    Returns:
        CAC calculation with breakdown and insights
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Get new customers in period
        new_customers_query = f"""
            SELECT COUNT(*) as new_customers,
                   AVG(total_spent) as avg_first_purchase
            FROM (
                SELECT c.customer_id, 
                       MIN(o.order_date) as first_order_date,
                       SUM(o.total_amount) as total_spent
                FROM raw_data.raw_customers c
                JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
                WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                GROUP BY c.customer_id
                HAVING MIN(o.order_date) BETWEEN '{start_date}' AND '{end_date}'
            ) first_orders
        """
        
        # Estimate marketing spend (placeholder - would come from marketing data)
        marketing_spend_query = f"""
            SELECT SUM(total_amount) * 0.15 as estimated_marketing_spend
            FROM raw_data.raw_orders
            WHERE order_date BETWEEN '{start_date}' AND '{end_date}'
            AND order_status NOT IN ('Cancelled', 'Returned')
        """
        
        customers_df = pd.read_sql_query(new_customers_query, conn)
        marketing_df = pd.read_sql_query(marketing_spend_query, conn)
        
        new_customers = customers_df.iloc[0]['new_customers']
        marketing_spend = marketing_df.iloc[0]['estimated_marketing_spend'] or 0
        avg_first_purchase = customers_df.iloc[0]['avg_first_purchase'] or 0
        
        cac = marketing_spend / new_customers if new_customers > 0 else 0
        
        result = f"""CUSTOMER ACQUISITION COST (CAC) ANALYSIS
Period: {start_date} to {end_date}

KEY METRICS:
• New Customers Acquired: {new_customers:,.0f}
• Estimated Marketing Spend: ${marketing_spend:,.2f}
• Customer Acquisition Cost: ${cac:.2f}
• Average First Purchase: ${avg_first_purchase:.2f}
• CAC Payback Ratio: {avg_first_purchase/cac:.1f}x

INSIGHTS:
• {'Good' if cac < avg_first_purchase else 'Concerning'} - CAC is {'lower' if cac < avg_first_purchase else 'higher'} than average first purchase
• {'Efficient' if cac < 50 else 'Expensive'} customer acquisition cost
• Payback period: {'Immediate' if avg_first_purchase > cac else 'Multiple orders needed'}
"""
        
        conn.close()
        return result
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error calculating CAC: {e}"


@tool
def calculate_customer_lifetime_value(cohort_months: int = 12) -> str:
    """
    Calculates Customer Lifetime Value (CLV) using cohort analysis.
    
    Args:
        cohort_months: Number of months to analyze for cohort behavior
        
    Returns:
        CLV calculation with cohort insights
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Cohort analysis for CLV
        cohort_query = f"""
            WITH customer_cohorts AS (
                SELECT 
                    c.customer_id,
                    DATE_TRUNC('month', MIN(o.order_date)) as cohort_month,
                    COUNT(DISTINCT o.order_id) as total_orders,
                    SUM(o.total_amount) as total_revenue,
                    MAX(o.order_date) - MIN(o.order_date) as customer_lifespan
                FROM raw_data.raw_customers c
                JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
                WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                    AND o.order_date >= CURRENT_DATE - INTERVAL '{cohort_months} months'
                GROUP BY c.customer_id
            ),
            cohort_metrics AS (
                SELECT 
                    cohort_month,
                    COUNT(*) as customers_in_cohort,
                    AVG(total_orders) as avg_orders_per_customer,
                    AVG(total_revenue) as avg_revenue_per_customer,
                    AVG(EXTRACT(days FROM customer_lifespan)) as avg_lifespan_days,
                    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY total_revenue) as median_clv
                FROM customer_cohorts
                GROUP BY cohort_month
                ORDER BY cohort_month DESC
            )
            SELECT 
                AVG(avg_revenue_per_customer) as overall_clv,
                AVG(avg_orders_per_customer) as avg_orders,
                AVG(avg_lifespan_days) as avg_lifespan_days,
                AVG(median_clv) as median_clv,
                COUNT(*) as cohorts_analyzed
            FROM cohort_metrics
        """
        
        clv_df = pd.read_sql_query(cohort_query, conn)
        
        if clv_df.empty:
            return "No data available for CLV calculation"
        
        clv_data = clv_df.iloc[0]
        overall_clv = clv_data['overall_clv'] or 0
        avg_orders = clv_data['avg_orders'] or 0  
        avg_lifespan = clv_data['avg_lifespan_days'] or 0
        median_clv = clv_data['median_clv'] or 0
        
        # Calculate additional metrics
        avg_order_value = overall_clv / avg_orders if avg_orders > 0 else 0
        monthly_clv = overall_clv / (avg_lifespan / 30) if avg_lifespan > 0 else 0
        
        result = f"""CUSTOMER LIFETIME VALUE (CLV) ANALYSIS
Analysis Period: Last {cohort_months} months

KEY METRICS:
• Average CLV: ${overall_clv:.2f}
• Median CLV: ${median_clv:.2f}
• Average Orders per Customer: {avg_orders:.1f}
• Average Order Value: ${avg_order_value:.2f}
• Average Customer Lifespan: {avg_lifespan:.0f} days
• Monthly CLV Rate: ${monthly_clv:.2f}/month

BUSINESS INSIGHTS:
• Customer Value Tier: {'High' if overall_clv > 500 else 'Medium' if overall_clv > 200 else 'Low'}
• Retention Quality: {'Excellent' if avg_lifespan > 180 else 'Good' if avg_lifespan > 90 else 'Needs Improvement'}
• Purchase Frequency: {'High' if avg_orders > 5 else 'Medium' if avg_orders > 2 else 'Low'}

RECOMMENDATIONS:
• {'Focus on premium customer retention' if overall_clv > 500 else 'Improve customer engagement and repeat purchases'}
• {'Maintain current strategy' if avg_lifespan > 180 else 'Implement retention campaigns'}
"""
        
        conn.close()
        return result
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error calculating CLV: {e}"


@tool
def calculate_monthly_recurring_revenue() -> str:
    """
    Calculates Monthly Recurring Revenue (MRR) and growth metrics.
    
    Returns:
        MRR analysis with growth trends and projections
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Monthly revenue analysis
        mrr_query = """
            WITH monthly_revenue AS (
                SELECT 
                    DATE_TRUNC('month', order_date) as month,
                    SUM(total_amount) as monthly_revenue,
                    COUNT(DISTINCT customer_id) as active_customers,
                    COUNT(DISTINCT order_id) as total_orders
                FROM raw_data.raw_orders
                WHERE order_status NOT IN ('Cancelled', 'Returned')
                    AND order_date >= CURRENT_DATE - INTERVAL '12 months'
                GROUP BY DATE_TRUNC('month', order_date)
                ORDER BY month
            ),
            revenue_growth AS (
                SELECT *,
                    LAG(monthly_revenue) OVER (ORDER BY month) as prev_month_revenue,
                    LAG(active_customers) OVER (ORDER BY month) as prev_month_customers
                FROM monthly_revenue
            )
            SELECT 
                month,
                monthly_revenue,
                active_customers,
                total_orders,
                CASE 
                    WHEN prev_month_revenue > 0 
                    THEN ((monthly_revenue - prev_month_revenue) / prev_month_revenue * 100)
                    ELSE 0 
                END as revenue_growth_rate,
                CASE 
                    WHEN prev_month_customers > 0 
                    THEN ((active_customers - prev_month_customers) / prev_month_customers * 100)
                    ELSE 0 
                END as customer_growth_rate
            FROM revenue_growth
            ORDER BY month DESC
        """
        
        mrr_df = pd.read_sql_query(mrr_query, conn)
        
        if mrr_df.empty:
            return "No data available for MRR calculation"
        
        # Current month metrics
        current_month = mrr_df.iloc[0]
        current_mrr = current_month['monthly_revenue']
        current_customers = current_month['active_customers']
        revenue_growth = current_month['revenue_growth_rate'] or 0
        customer_growth = current_month['customer_growth_rate'] or 0
        
        # Calculate averages
        avg_mrr = mrr_df['monthly_revenue'].mean()
        avg_customers = mrr_df['active_customers'].mean()
        avg_revenue_per_customer = current_mrr / current_customers if current_customers > 0 else 0
        
        # Projections
        projected_next_month = current_mrr * (1 + revenue_growth/100) if revenue_growth > 0 else current_mrr
        
        result = f"""MONTHLY RECURRING REVENUE (MRR) ANALYSIS

CURRENT MONTH METRICS:
• Current MRR: ${current_mrr:,.2f}
• Active Customers: {current_customers:,.0f}
• Revenue per Customer: ${avg_revenue_per_customer:.2f}
• Month-over-Month Growth: {revenue_growth:+.1f}%
• Customer Growth Rate: {customer_growth:+.1f}%

TREND ANALYSIS (12 months):
• Average Monthly Revenue: ${avg_mrr:,.2f}
• Average Active Customers: {avg_customers:,.0f}
• Revenue Trend: {'Growing' if revenue_growth > 0 else 'Declining' if revenue_growth < 0 else 'Stable'}
• Growth Status: {'Strong' if revenue_growth > 10 else 'Moderate' if revenue_growth > 5 else 'Slow'}

PROJECTIONS:
• Next Month Projected MRR: ${projected_next_month:,.2f}
• Annual Run Rate: ${current_mrr * 12:,.2f}

INSIGHTS:
• MRR Health: {'Excellent' if revenue_growth > 15 else 'Good' if revenue_growth > 5 else 'Needs Attention'}
• Customer Base: {'Expanding' if customer_growth > 0 else 'Contracting'}
• Revenue Quality: {'High' if avg_revenue_per_customer > 100 else 'Moderate'}
"""
        
        conn.close()
        return result
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error calculating MRR: {e}"


@tool
def calculate_comprehensive_business_kpis(period_days: int = 30) -> str:
    """
    Calculates comprehensive business KPIs dashboard with all key metrics.
    
    Args:
        period_days: Analysis period in days (default 30)
        
    Returns:
        Comprehensive business KPI report
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Comprehensive KPI query
        kpi_query = f"""
            WITH period_metrics AS (
                SELECT 
                    -- Revenue Metrics
                    SUM(CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days} days' 
                        THEN total_amount ELSE 0 END) as current_period_revenue,
                    SUM(CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days * 2} days' 
                        AND order_date < CURRENT_DATE - INTERVAL '{period_days} days'
                        THEN total_amount ELSE 0 END) as previous_period_revenue,
                    
                    -- Customer Metrics  
                    COUNT(DISTINCT CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days} days'
                        THEN customer_id END) as current_period_customers,
                    COUNT(DISTINCT CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days * 2} days'
                        AND order_date < CURRENT_DATE - INTERVAL '{period_days} days'
                        THEN customer_id END) as previous_period_customers,
                    
                    -- Order Metrics
                    COUNT(CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days} days'
                        THEN order_id END) as current_period_orders,
                    COUNT(CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days * 2} days'
                        AND order_date < CURRENT_DATE - INTERVAL '{period_days} days'  
                        THEN order_id END) as previous_period_orders,
                        
                    -- Average Order Value
                    AVG(CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days} days'
                        THEN total_amount END) as current_aov,
                    AVG(CASE WHEN order_date >= CURRENT_DATE - INTERVAL '{period_days * 2} days'
                        AND order_date < CURRENT_DATE - INTERVAL '{period_days} days'
                        THEN total_amount END) as previous_aov
                        
                FROM raw_data.raw_orders
                WHERE order_status NOT IN ('Cancelled', 'Returned')
                    AND order_date >= CURRENT_DATE - INTERVAL '{period_days * 2} days'
            )
            SELECT *,
                CASE WHEN previous_period_revenue > 0 
                    THEN ((current_period_revenue - previous_period_revenue) / previous_period_revenue * 100)
                    ELSE 0 END as revenue_growth_rate,
                CASE WHEN previous_period_customers > 0
                    THEN ((current_period_customers - previous_period_customers) / previous_period_customers * 100)
                    ELSE 0 END as customer_growth_rate,
                CASE WHEN previous_period_orders > 0
                    THEN ((current_period_orders - previous_period_orders) / previous_period_orders * 100)
                    ELSE 0 END as order_growth_rate,
                CASE WHEN previous_aov > 0
                    THEN ((current_aov - previous_aov) / previous_aov * 100)
                    ELSE 0 END as aov_growth_rate
            FROM period_metrics
        """
        
        kpi_df = pd.read_sql_query(kpi_query, conn)
        
        if kpi_df.empty:
            return "No data available for KPI calculations"
        
        data = kpi_df.iloc[0]
        
        result = f"""COMPREHENSIVE BUSINESS KPIs DASHBOARD
Analysis Period: Last {period_days} days vs Previous {period_days} days

📊 REVENUE PERFORMANCE
• Current Period Revenue: ${data['current_period_revenue']:,.2f}
• Previous Period Revenue: ${data['previous_period_revenue']:,.2f}
• Revenue Growth: {data['revenue_growth_rate']:+.1f}%
• Revenue Status: {'📈 Growing' if data['revenue_growth_rate'] > 0 else '📉 Declining' if data['revenue_growth_rate'] < 0 else '➡️ Stable'}

👥 CUSTOMER METRICS  
• Active Customers: {data['current_period_customers']:,.0f}
• Customer Growth: {data['customer_growth_rate']:+.1f}%
• Revenue per Customer: ${data['current_period_revenue'] / data['current_period_customers'] if data['current_period_customers'] > 0 else 0:.2f}

🛒 ORDER PERFORMANCE
• Total Orders: {data['current_period_orders']:,.0f}
• Order Growth: {data['order_growth_rate']:+.1f}%
• Average Order Value: ${data['current_aov']:.2f}
• AOV Growth: {data['aov_growth_rate']:+.1f}%

📈 GROWTH INDICATORS
• Overall Business Health: {'🟢 Excellent' if data['revenue_growth_rate'] > 20 else '🟡 Good' if data['revenue_growth_rate'] > 5 else '🔴 Needs Attention'}
• Customer Acquisition: {'🟢 Strong' if data['customer_growth_rate'] > 10 else '🟡 Moderate' if data['customer_growth_rate'] > 0 else '🔴 Declining'}
• Order Efficiency: {'🟢 Improving' if data['aov_growth_rate'] > 0 else '🔴 Declining'}

💡 KEY INSIGHTS
• Primary Growth Driver: {'Customer Acquisition' if data['customer_growth_rate'] > data['aov_growth_rate'] else 'Order Value Optimization'}
• Focus Area: {'Scale operations' if data['revenue_growth_rate'] > 15 else 'Improve efficiency' if data['revenue_growth_rate'] > 0 else 'Address revenue decline'}
• Strategic Priority: {'Maintain momentum' if data['revenue_growth_rate'] > 10 else 'Drive growth initiatives'}
"""
        
        conn.close()
        return result
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error calculating comprehensive KPIs: {e}"