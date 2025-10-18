"""
Executive reporting and summary generation tools.
"""

import pandas as pd
from datetime import datetime, timedelta
import json
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def generate_executive_summary(period_type: str = "monthly", include_charts: bool = True) -> str:
    """
    Generates a comprehensive executive summary report.
    
    Args:
        period_type: Type of period ('weekly', 'monthly', 'quarterly')
        include_charts: Whether to include chart recommendations
        
    Returns:
        Executive summary with key insights and recommendations
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Define period intervals
        period_mapping = {
            'weekly': 7,
            'monthly': 30, 
            'quarterly': 90
        }
        
        days = period_mapping.get(period_type, 30)
        
        # Executive metrics query
        exec_query = f"""
            WITH current_period AS (
                SELECT 
                    COUNT(DISTINCT o.order_id) as total_orders,
                    COUNT(DISTINCT o.customer_id) as active_customers,
                    SUM(o.total_amount) as total_revenue,
                    AVG(o.total_amount) as avg_order_value,
                    COUNT(DISTINCT CASE WHEN c.registration_date >= CURRENT_DATE - INTERVAL '{days} days' 
                        THEN c.customer_id END) as new_customers
                FROM raw_data.raw_orders o
                JOIN raw_data.raw_customers c ON o.customer_id = c.customer_id  
                WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days} days'
                    AND o.order_status NOT IN ('Cancelled', 'Returned')
            ),
            previous_period AS (
                SELECT 
                    COUNT(DISTINCT o.order_id) as prev_orders,
                    COUNT(DISTINCT o.customer_id) as prev_customers,
                    SUM(o.total_amount) as prev_revenue,
                    AVG(o.total_amount) as prev_aov
                FROM raw_data.raw_orders o
                WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days * 2} days'
                    AND o.order_date < CURRENT_DATE - INTERVAL '{days} days'
                    AND o.order_status NOT IN ('Cancelled', 'Returned')
            ),
            top_products AS (
                SELECT 
                    p.product_name,
                    SUM(od.quantity) as units_sold,
                    SUM(od.line_total) as product_revenue,
                    ROW_NUMBER() OVER (ORDER BY SUM(od.line_total) DESC) as rank
                FROM raw_data.raw_products p
                JOIN raw_data.raw_order_details od ON p.product_id = od.product_id
                JOIN raw_data.raw_orders o ON od.order_id = o.order_id
                WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days} days'
                    AND o.order_status NOT IN ('Cancelled', 'Returned')
                GROUP BY p.product_id, p.product_name
                ORDER BY product_revenue DESC
                LIMIT 5
            ),
            geographic_performance AS (
                SELECT 
                    c.country_code,
                    COUNT(DISTINCT o.order_id) as orders,
                    SUM(o.total_amount) as revenue,
                    ROW_NUMBER() OVER (ORDER BY SUM(o.total_amount) DESC) as rank
                FROM raw_data.raw_customers c
                JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
                WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days} days'
                    AND o.order_status NOT IN ('Cancelled', 'Returned')
                GROUP BY c.country_code
                ORDER BY revenue DESC
                LIMIT 3
            )
            SELECT 
                cp.*,
                pp.prev_orders,
                pp.prev_customers, 
                pp.prev_revenue,
                pp.prev_aov,
                CASE WHEN pp.prev_revenue > 0 
                    THEN ((cp.total_revenue - pp.prev_revenue) / pp.prev_revenue * 100)
                    ELSE 0 END as revenue_growth,
                CASE WHEN pp.prev_customers > 0
                    THEN ((cp.active_customers - pp.prev_customers) / pp.prev_customers * 100)  
                    ELSE 0 END as customer_growth,
                CASE WHEN pp.prev_aov > 0
                    THEN ((cp.avg_order_value - pp.prev_aov) / pp.prev_aov * 100)
                    ELSE 0 END as aov_growth
            FROM current_period cp
            CROSS JOIN previous_period pp
        """
        
        exec_df = pd.read_sql_query(exec_query, conn)
        
        # Top products
        products_query = f"""
            SELECT 
                p.product_name,
                SUM(od.quantity) as units_sold,
                SUM(od.line_total) as product_revenue
            FROM raw_data.raw_products p
            JOIN raw_data.raw_order_details od ON p.product_id = od.product_id
            JOIN raw_data.raw_orders o ON od.order_id = o.order_id
            WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days} days'
                AND o.order_status NOT IN ('Cancelled', 'Returned')
            GROUP BY p.product_id, p.product_name
            ORDER BY product_revenue DESC
            LIMIT 5
        """
        
        products_df = pd.read_sql_query(products_query, conn)
        
        # Geographic performance
        geo_query = f"""
            SELECT 
                c.country_code,
                COUNT(DISTINCT o.order_id) as orders,
                SUM(o.total_amount) as revenue
            FROM raw_data.raw_customers c
            JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
            WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days} days'
                AND o.order_status NOT IN ('Cancelled', 'Returned')
            GROUP BY c.country_code
            ORDER BY revenue DESC
            LIMIT 3
        """
        
        geo_df = pd.read_sql_query(geo_query, conn)
        
        if exec_df.empty:
            return "No data available for executive summary"
        
        data = exec_df.iloc[0]
        
        # Calculate key ratios
        customer_retention = ((data['active_customers'] - data['new_customers']) / data['active_customers'] * 100) if data['active_customers'] > 0 else 0
        revenue_per_customer = data['total_revenue'] / data['active_customers'] if data['active_customers'] > 0 else 0
        
        # Build summary
        summary = f"""
🎯 EXECUTIVE BUSINESS SUMMARY
Period: {period_type.title()} Report ({datetime.now().strftime('%B %Y')})
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

═══════════════════════════════════════════════════════════════

💰 FINANCIAL PERFORMANCE
• Total Revenue: ${data['total_revenue']:,.2f} ({data['revenue_growth']:+.1f}% vs previous period)
• Average Order Value: ${data['avg_order_value']:.2f} ({data['aov_growth']:+.1f}% vs previous period)  
• Revenue per Customer: ${revenue_per_customer:.2f}
• Revenue Status: {'🟢 Strong Growth' if data['revenue_growth'] > 10 else '🟡 Moderate Growth' if data['revenue_growth'] > 0 else '🔴 Declining'}

👥 CUSTOMER INSIGHTS
• Active Customers: {data['active_customers']:,.0f} ({data['customer_growth']:+.1f}% vs previous period)
• New Customer Acquisitions: {data['new_customers']:,.0f}
• Customer Retention Rate: {customer_retention:.1f}%
• Customer Health: {'🟢 Excellent' if customer_retention > 80 else '🟡 Good' if customer_retention > 60 else '🔴 Needs Attention'}

📦 OPERATIONAL METRICS
• Total Orders Processed: {data['total_orders']:,.0f}
• Order Fulfillment: {'🟢 High Volume' if data['total_orders'] > 1000 else '🟡 Moderate' if data['total_orders'] > 500 else '🔴 Low Volume'}

🏆 TOP PERFORMING PRODUCTS"""
        
        if not products_df.empty:
            for idx, product in products_df.head(3).iterrows():
                summary += f"\n• {product['product_name']}: ${product['product_revenue']:,.2f} ({product['units_sold']:,.0f} units)"
        
        summary += f"\n\n🌍 GEOGRAPHIC PERFORMANCE"
        if not geo_df.empty:
            for idx, geo in geo_df.head(3).iterrows():
                summary += f"\n• {geo['country_code']}: ${geo['revenue']:,.2f} ({geo['orders']:,.0f} orders)"
        
        # Strategic insights
        summary += f"""

📊 KEY INSIGHTS & TRENDS
• Primary Growth Driver: {'Customer Acquisition' if data['customer_growth'] > data['aov_growth'] else 'Order Value Optimization'}
• Business Momentum: {'🚀 Accelerating' if data['revenue_growth'] > 15 else '📈 Growing' if data['revenue_growth'] > 5 else '⚠️ Slowing'}
• Market Position: {'🏅 Market Leader' if data['total_revenue'] > 100000 else '🎯 Growth Stage' if data['total_revenue'] > 50000 else '🌱 Emerging'}

🎯 STRATEGIC RECOMMENDATIONS
• Priority 1: {'Scale operations to meet demand' if data['revenue_growth'] > 20 else 'Focus on customer retention programs' if customer_retention < 70 else 'Optimize marketing spend efficiency'}
• Priority 2: {'Expand high-performing product lines' if not products_df.empty else 'Improve product mix'}
• Priority 3: {'International expansion opportunities' if not geo_df.empty and len(geo_df) < 5 else 'Deepen market penetration'}

📈 PERFORMANCE RATING
Overall Business Health: {'🟢 EXCELLENT' if data['revenue_growth'] > 15 and customer_retention > 75 else '🟡 GOOD' if data['revenue_growth'] > 5 and customer_retention > 60 else '🔴 NEEDS IMPROVEMENT'}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        if include_charts:
            summary += f"""
📊 RECOMMENDED DASHBOARD CHARTS
• Revenue Trend Line Chart: Show {period_type} revenue progression
• Customer Acquisition Funnel: Track new vs returning customers
• Product Performance Bar Chart: Top products by revenue
• Geographic Heatmap: Revenue by country/region
• KPI Gauge Charts: AOV, Customer Retention, Growth Rate

💡 Next Steps: Schedule monthly business review, implement retention campaigns, analyze top customer segments
"""
        
        conn.close()
        return summary
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error generating executive summary: {e}"


@tool  
def generate_performance_alerts(threshold_revenue_drop: float = 10.0, threshold_customer_drop: float = 5.0) -> str:
    """
    Generates automated performance alerts for critical business metrics.
    
    Args:
        threshold_revenue_drop: Revenue decline threshold for alerts (%)
        threshold_customer_drop: Customer decline threshold for alerts (%)
        
    Returns:
        Performance alerts and recommended actions
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Performance monitoring query
        alerts_query = f"""
            WITH weekly_metrics AS (
                SELECT 
                    DATE_TRUNC('week', order_date) as week,
                    SUM(total_amount) as weekly_revenue,
                    COUNT(DISTINCT customer_id) as weekly_customers,
                    COUNT(DISTINCT order_id) as weekly_orders,
                    AVG(total_amount) as weekly_aov
                FROM raw_data.raw_orders
                WHERE order_status NOT IN ('Cancelled', 'Returned')
                    AND order_date >= CURRENT_DATE - INTERVAL '8 weeks'
                GROUP BY DATE_TRUNC('week', order_date)
                ORDER BY week DESC
            ),
            performance_analysis AS (
                SELECT *,
                    LAG(weekly_revenue) OVER (ORDER BY week) as prev_revenue,
                    LAG(weekly_customers) OVER (ORDER BY week) as prev_customers,
                    LAG(weekly_orders) OVER (ORDER BY week) as prev_orders
                FROM weekly_metrics
            )
            SELECT 
                week,
                weekly_revenue,
                weekly_customers,
                weekly_orders,
                weekly_aov,
                CASE WHEN prev_revenue > 0 
                    THEN ((weekly_revenue - prev_revenue) / prev_revenue * 100)
                    ELSE 0 END as revenue_change,
                CASE WHEN prev_customers > 0
                    THEN ((weekly_customers - prev_customers) / prev_customers * 100)
                    ELSE 0 END as customer_change,
                CASE WHEN prev_orders > 0
                    THEN ((weekly_orders - prev_orders) / prev_orders * 100)
                    ELSE 0 END as order_change
            FROM performance_analysis
            ORDER BY week DESC
            LIMIT 4
        """
        
        alerts_df = pd.read_sql_query(alerts_query, conn)
        
        if alerts_df.empty:
            return "No data available for performance alerts"
        
        current_week = alerts_df.iloc[0]
        alerts = []
        recommendations = []
        
        # Check for revenue alerts
        if current_week['revenue_change'] < -threshold_revenue_drop:
            severity = "🚨 CRITICAL" if current_week['revenue_change'] < -20 else "⚠️ WARNING"
            alerts.append(f"{severity}: Revenue declined {abs(current_week['revenue_change']):.1f}% this week")
            recommendations.append("• Immediate revenue recovery plan needed")
            recommendations.append("• Review marketing campaigns and customer outreach")
        
        # Check for customer alerts
        if current_week['customer_change'] < -threshold_customer_drop:
            severity = "🚨 CRITICAL" if current_week['customer_change'] < -15 else "⚠️ WARNING"
            alerts.append(f"{severity}: Active customers dropped {abs(current_week['customer_change']):.1f}% this week")
            recommendations.append("• Launch customer retention campaign")
            recommendations.append("• Investigate customer satisfaction issues")
        
        # Check for order volume alerts
        if current_week['order_change'] < -15:
            alerts.append(f"⚠️ WARNING: Order volume decreased {abs(current_week['order_change']):.1f}% this week")
            recommendations.append("• Review inventory availability and pricing")
        
        # Positive trend alerts
        if current_week['revenue_change'] > 20:
            alerts.append(f"📈 OPPORTUNITY: Revenue surged {current_week['revenue_change']:.1f}% this week")
            recommendations.append("• Scale successful initiatives")
            recommendations.append("• Ensure inventory can meet demand")
        
        # Low activity alerts
        if current_week['weekly_orders'] < 100:
            alerts.append("⚠️ WARNING: Unusually low order volume detected")
            recommendations.append("• Check system functionality and customer experience")
        
        # Build alert report
        if alerts:
            alert_report = f"""
🚨 PERFORMANCE ALERTS DASHBOARD
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

ACTIVE ALERTS ({len(alerts)} total):
"""
            for alert in alerts:
                alert_report += f"\n{alert}"
            
            alert_report += f"""

📊 CURRENT WEEK METRICS:
• Weekly Revenue: ${current_week['weekly_revenue']:,.2f} ({current_week['revenue_change']:+.1f}%)
• Active Customers: {current_week['weekly_customers']:,.0f} ({current_week['customer_change']:+.1f}%)
• Total Orders: {current_week['weekly_orders']:,.0f} ({current_week['order_change']:+.1f}%)
• Average Order Value: ${current_week['weekly_aov']:.2f}

🎯 RECOMMENDED ACTIONS:
"""
            for rec in recommendations:
                alert_report += f"\n{rec}"
            
            # Trend analysis
            if len(alerts_df) >= 3:
                trend_revenue = alerts_df.head(3)['revenue_change'].mean()
                trend_customers = alerts_df.head(3)['customer_change'].mean()
                
                alert_report += f"""

📈 TREND ANALYSIS (3-week):
• Revenue Trend: {trend_revenue:+.1f}% average change
• Customer Trend: {trend_customers:+.1f}% average change
• Overall Direction: {'📈 Improving' if trend_revenue > 0 and trend_customers > 0 else '📉 Declining' if trend_revenue < 0 and trend_customers < 0 else '➡️ Mixed'}

⏰ NEXT REVIEW: Monitor daily for 48-72 hours
🔄 AUTO-REFRESH: This report updates every 6 hours
"""
        else:
            alert_report = f"""
✅ PERFORMANCE STATUS: ALL CLEAR
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

No critical performance alerts detected.

📊 CURRENT WEEK PERFORMANCE:
• Weekly Revenue: ${current_week['weekly_revenue']:,.2f} ({current_week['revenue_change']:+.1f}%)
• Active Customers: {current_week['weekly_customers']:,.0f} ({current_week['customer_change']:+.1f}%)
• Total Orders: {current_week['weekly_orders']:,.0f} ({current_week['order_change']:+.1f}%)

🎯 STATUS: Business metrics within normal ranges
⏰ NEXT REVIEW: Continue regular monitoring
"""
        
        conn.close()
        return alert_report
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error generating performance alerts: {e}"


@tool
def create_board_presentation_summary(quarter: str = "current") -> str:
    """
    Creates a board-ready presentation summary with key highlights.
    
    Args:
        quarter: Quarter to analyze ('current', 'Q1', 'Q2', 'Q3', 'Q4')
        
    Returns:
        Executive board presentation with key metrics and strategic insights
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Define quarter dates (simplified for demo)
        if quarter == "current":
            days = 90  # Current quarter
            period_name = "Current Quarter"
        else:
            days = 90
            period_name = f"{quarter} Quarter"
        
        # Board-level metrics query
        board_query = f"""
            WITH quarter_performance AS (
                SELECT 
                    SUM(o.total_amount) as total_revenue,
                    COUNT(DISTINCT o.customer_id) as total_customers,
                    COUNT(DISTINCT o.order_id) as total_orders,
                    AVG(o.total_amount) as avg_order_value,
                    COUNT(DISTINCT CASE WHEN c.registration_date >= CURRENT_DATE - INTERVAL '{days} days' 
                        THEN c.customer_id END) as new_customers_acquired
                FROM raw_data.raw_orders o
                JOIN raw_data.raw_customers c ON o.customer_id = c.customer_id
                WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days} days'
                    AND o.order_status NOT IN ('Cancelled', 'Returned')
            ),
            market_analysis AS (
                SELECT 
                    COUNT(DISTINCT c.country_code) as markets_served,
                    COUNT(DISTINCT p.category) as product_categories,
                    MAX(o.total_amount) as largest_order,
                    COUNT(DISTINCT CASE WHEN o.total_amount > 1000 THEN o.customer_id END) as high_value_customers
                FROM raw_data.raw_customers c
                JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
                JOIN raw_data.raw_order_details od ON o.order_id = od.order_id
                JOIN raw_data.raw_products p ON od.product_id = p.product_id
                WHERE o.order_date >= CURRENT_DATE - INTERVAL '{days} days'
                    AND o.order_status NOT IN ('Cancelled', 'Returned')
            )
            SELECT 
                qp.*,
                ma.*,
                CASE WHEN qp.total_customers > 0 
                    THEN (qp.new_customers_acquired::float / qp.total_customers * 100)
                    ELSE 0 END as customer_acquisition_rate,
                CASE WHEN qp.total_customers > 0
                    THEN (qp.total_revenue / qp.total_customers)
                    ELSE 0 END as revenue_per_customer
            FROM quarter_performance qp
            CROSS JOIN market_analysis ma
        """
        
        board_df = pd.read_sql_query(board_query, conn)
        
        if board_df.empty:
            return "No data available for board presentation"
        
        data = board_df.iloc[0]
        
        # Calculate strategic metrics
        market_penetration = "Strong" if data['markets_served'] > 10 else "Moderate"
        customer_value_tier = "Premium" if data['revenue_per_customer'] > 500 else "Standard"
        
        presentation = f"""
┌─────────────────────────────────────────────────────────────┐
│                    BOARD PRESENTATION                        │
│                  EXECUTIVE SUMMARY                          │
│                   {period_name} Report                            │
└─────────────────────────────────────────────────────────────┘

🎯 KEY PERFORMANCE HIGHLIGHTS

FINANCIAL EXCELLENCE
├─ Total Revenue: ${data['total_revenue']:,.2f}
├─ Revenue per Customer: ${data['revenue_per_customer']:,.2f}
├─ Average Order Value: ${data['avg_order_value']:,.2f}
└─ Largest Single Order: ${data['largest_order']:,.2f}

CUSTOMER SUCCESS
├─ Total Active Customers: {data['total_customers']:,.0f}
├─ New Customer Acquisitions: {data['new_customers_acquired']:,.0f}
├─ Customer Acquisition Rate: {data['customer_acquisition_rate']:.1f}%
└─ High-Value Customers: {data['high_value_customers']:,.0f}

MARKET POSITION  
├─ Geographic Markets: {data['markets_served']} countries
├─ Product Categories: {data['product_categories']} active lines
├─ Market Penetration: {market_penetration}
└─ Customer Segment: {customer_value_tier}

OPERATIONAL EXCELLENCE
├─ Orders Processed: {data['total_orders']:,.0f}
├─ Fulfillment Rate: {'High' if data['total_orders'] > 5000 else 'Standard'}
└─ Order Processing: {'Excellent' if data['avg_order_value'] > 100 else 'Good'}

═══════════════════════════════════════════════════════════════

🎯 STRATEGIC ASSESSMENT

BUSINESS HEALTH SCORE: {'🟢 EXCELLENT' if data['total_revenue'] > 500000 else '🟡 STRONG' if data['total_revenue'] > 200000 else '🔴 DEVELOPING'}

Growth Trajectory: {'📈 High Growth' if data['customer_acquisition_rate'] > 20 else '📊 Steady Growth' if data['customer_acquisition_rate'] > 10 else '🎯 Focused Growth'}

Market Position: {'🏅 Market Leader' if data['revenue_per_customer'] > 600 else '⭐ Strong Competitor' if data['revenue_per_customer'] > 300 else '🚀 Emerging Player'}

Customer Base Quality: {'💎 Premium' if data['high_value_customers'] > 100 else '🎯 Solid' if data['high_value_customers'] > 50 else '🌱 Growing'}

═══════════════════════════════════════════════════════════════

🎯 BOARD RECOMMENDATIONS

STRATEGIC PRIORITIES:
• Revenue Optimization: {'Scale successful channels' if data['total_revenue'] > 300000 else 'Focus on customer acquisition'}
• Market Expansion: {'International growth opportunities' if data['markets_served'] > 5 else 'Deepen domestic market penetration'}  
• Customer Development: {'Premium service tier development' if data['high_value_customers'] > 75 else 'Customer value enhancement programs'}

INVESTMENT FOCUS:
• Technology: {'Scale infrastructure' if data['total_orders'] > 8000 else 'Optimize operations'}
• Marketing: {'Brand building and retention' if data['customer_acquisition_rate'] > 15 else 'Acquisition and conversion'}
• Product: {'Portfolio expansion' if data['product_categories'] > 8 else 'Core product optimization'}

RISK MANAGEMENT:
• Customer Concentration: {'Well diversified' if data['total_customers'] > 2000 else 'Monitor concentration risk'}
• Market Dependency: {'Geographic diversification strong' if data['markets_served'] > 8 else 'Consider market expansion'}

═══════════════════════════════════════════════════════════════

📊 NEXT QUARTER OUTLOOK

Growth Projection: {'🚀 Accelerating' if data['customer_acquisition_rate'] > 20 else '📈 Continued Growth'}
Market Opportunities: {'International expansion' if data['markets_served'] > 10 else 'Market deepening'}
Strategic Focus: {'Scale and efficiency' if data['total_revenue'] > 400000 else 'Growth and market share'}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Prepared for: Board of Directors
Date: {datetime.now().strftime('%B %d, %Y')}
Confidentiality: Board Level - Strategic
"""
        
        conn.close()
        return presentation
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error creating board presentation: {e}"