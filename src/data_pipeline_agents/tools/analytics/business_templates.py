"""
Business analysis templates and industry-specific workflows.
"""

import pandas as pd
from datetime import datetime, timedelta
import json
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def run_cohort_analysis_template(cohort_period: str = "monthly") -> str:
    """
    Runs a comprehensive cohort analysis template for customer retention.
    
    Args:
        cohort_period: Cohort grouping period ('weekly', 'monthly', 'quarterly')
        
    Returns:
        Detailed cohort analysis with retention metrics
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        period_format = {
            'weekly': 'week',
            'monthly': 'month', 
            'quarterly': 'quarter'
        }
        
        period = period_format.get(cohort_period, 'month')
        
        cohort_query = f"""
            WITH customer_cohorts AS (
                SELECT 
                    c.customer_id,
                    DATE_TRUNC('{period}', MIN(o.order_date)) as cohort_period,
                    DATE_TRUNC('{period}', o.order_date) as order_period,
                    ROW_NUMBER() OVER (PARTITION BY c.customer_id ORDER BY o.order_date) as order_number,
                    o.total_amount
                FROM raw_data.raw_customers c
                JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
                WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                    AND o.order_date >= CURRENT_DATE - INTERVAL '12 months'
                GROUP BY c.customer_id, DATE_TRUNC('{period}', o.order_date), o.order_date, o.total_amount
            ),
            cohort_data AS (
                SELECT 
                    cohort_period,
                    order_period,
                    EXTRACT('{period}' FROM AGE(order_period, cohort_period)) as period_number,
                    COUNT(DISTINCT customer_id) as customers,
                    SUM(total_amount) as revenue,
                    AVG(total_amount) as avg_order_value
                FROM customer_cohorts
                GROUP BY cohort_period, order_period
                ORDER BY cohort_period, order_period
            ),
            cohort_sizes AS (
                SELECT 
                    cohort_period,
                    COUNT(DISTINCT customer_id) as cohort_size,
                    SUM(total_amount) as cohort_revenue
                FROM customer_cohorts
                WHERE order_number = 1
                GROUP BY cohort_period
            )
            SELECT 
                cd.cohort_period,
                cd.period_number,
                cd.customers,
                cs.cohort_size,
                ROUND((cd.customers::float / cs.cohort_size * 100), 2) as retention_rate,
                cd.revenue,
                cs.cohort_revenue,
                cd.avg_order_value
            FROM cohort_data cd
            JOIN cohort_sizes cs ON cd.cohort_period = cs.cohort_period
            WHERE cd.period_number <= 6  -- Limit to 6 periods for readability
            ORDER BY cd.cohort_period DESC, cd.period_number
        """
        
        cohort_df = pd.read_sql_query(cohort_query, conn)
        
        if cohort_df.empty:
            return "No data available for cohort analysis"
        
        # Build cohort analysis report
        analysis = f"""
📊 CUSTOMER COHORT ANALYSIS REPORT
Analysis Type: {cohort_period.title()} Cohorts
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

═══════════════════════════════════════════════════════════════

🎯 COHORT RETENTION ANALYSIS

"""
        
        # Group by cohort for better presentation
        cohorts = cohort_df.groupby('cohort_period')
        
        for cohort_date, cohort_data in cohorts:
            cohort_data_sorted = cohort_data.sort_values('period_number')
            cohort_size = cohort_data_sorted.iloc[0]['cohort_size']
            
            analysis += f"""
📅 COHORT: {cohort_date.strftime('%Y-%m')}
Initial Size: {cohort_size:,.0f} customers
Cohort Revenue: ${cohort_data_sorted.iloc[0]['cohort_revenue']:,.2f}

Retention Progression:"""
            
            for _, row in cohort_data_sorted.iterrows():
                period_label = f"Period {int(row['period_number'])}" if row['period_number'] > 0 else "Initial"
                analysis += f"""
• {period_label}: {row['retention_rate']:.1f}% ({row['customers']:,.0f} customers, ${row['revenue']:,.2f} revenue)"""
            
            analysis += "\n"
        
        # Calculate overall insights
        avg_retention_p1 = cohort_df[cohort_df['period_number'] == 1]['retention_rate'].mean()
        avg_retention_p3 = cohort_df[cohort_df['period_number'] == 3]['retention_rate'].mean() 
        avg_retention_p6 = cohort_df[cohort_df['period_number'] == 6]['retention_rate'].mean()
        
        analysis += f"""
🎯 KEY COHORT INSIGHTS

RETENTION BENCHMARKS:
• Period 1 Retention: {avg_retention_p1:.1f}% average
• Period 3 Retention: {avg_retention_p3:.1f}% average  
• Period 6 Retention: {avg_retention_p6:.1f}% average

RETENTION QUALITY:
• Short-term Retention: {'🟢 Excellent' if avg_retention_p1 > 60 else '🟡 Good' if avg_retention_p1 > 40 else '🔴 Poor'}
• Long-term Retention: {'🟢 Strong' if avg_retention_p6 > 25 else '🟡 Moderate' if avg_retention_p6 > 15 else '🔴 Weak'}

💡 STRATEGIC RECOMMENDATIONS:
• Focus Area: {'Long-term engagement' if avg_retention_p1 > 50 and avg_retention_p6 < 20 else 'Initial onboarding' if avg_retention_p1 < 40 else 'Maintain current approach'}
• Investment Priority: {'Retention programs' if avg_retention_p3 < 30 else 'Growth initiatives'}
• Customer Journey: {'Optimize early experience' if avg_retention_p1 < 50 else 'Enhance ongoing value'}

═══════════════════════════════════════════════════════════════
"""
        
        conn.close()
        return analysis
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error running cohort analysis: {e}"


@tool
def run_rfm_analysis_template() -> str:
    """
    Runs RFM (Recency, Frequency, Monetary) analysis template for customer segmentation.
    
    Returns:
        Comprehensive RFM analysis with customer segments
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        rfm_query = """
            WITH customer_rfm AS (
                SELECT 
                    c.customer_id,
                    c.first_name || ' ' || c.last_name as customer_name,
                    MAX(o.order_date) as last_order_date,
                    CURRENT_DATE - MAX(o.order_date) as recency_days,
                    COUNT(DISTINCT o.order_id) as frequency,
                    SUM(o.total_amount) as monetary_value,
                    AVG(o.total_amount) as avg_order_value
                FROM raw_data.raw_customers c
                JOIN raw_data.raw_orders o ON c.customer_id = o.customer_id
                WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                    AND o.order_date >= CURRENT_DATE - INTERVAL '12 months'
                GROUP BY c.customer_id, c.first_name, c.last_name
            ),
            rfm_scores AS (
                SELECT *,
                    NTILE(5) OVER (ORDER BY recency_days ASC) as R_score,
                    NTILE(5) OVER (ORDER BY frequency DESC) as F_score, 
                    NTILE(5) OVER (ORDER BY monetary_value DESC) as M_score
                FROM customer_rfm
            ),
            rfm_segments AS (
                SELECT *,
                    CASE 
                        WHEN R_score >= 4 AND F_score >= 4 AND M_score >= 4 THEN 'Champions'
                        WHEN R_score >= 4 AND F_score >= 3 AND M_score >= 3 THEN 'Loyal Customers'
                        WHEN R_score >= 4 AND F_score <= 2 AND M_score >= 3 THEN 'Potential Loyalists'
                        WHEN R_score >= 3 AND F_score <= 2 AND M_score <= 2 THEN 'New Customers'
                        WHEN R_score >= 3 AND F_score >= 3 AND M_score >= 3 THEN 'Promising'
                        WHEN R_score <= 2 AND F_score >= 3 AND M_score >= 3 THEN 'Need Attention'
                        WHEN R_score <= 2 AND F_score <= 2 AND M_score >= 3 THEN 'About to Sleep'
                        WHEN R_score <= 2 AND F_score >= 4 AND M_score <= 2 THEN 'At Risk'
                        WHEN R_score <= 1 AND F_score <= 1 AND M_score <= 2 THEN 'Lost'
                        ELSE 'Others'
                    END as customer_segment
                FROM rfm_scores
            )
            SELECT 
                customer_segment,
                COUNT(*) as customer_count,
                ROUND(AVG(recency_days), 1) as avg_recency,
                ROUND(AVG(frequency), 1) as avg_frequency,
                ROUND(AVG(monetary_value), 2) as avg_monetary,
                ROUND(AVG(R_score), 1) as avg_R_score,
                ROUND(AVG(F_score), 1) as avg_F_score,
                ROUND(AVG(M_score), 1) as avg_M_score,
                ROUND(SUM(monetary_value), 2) as segment_revenue,
                ROUND((COUNT(*)::float / SUM(COUNT(*)) OVER () * 100), 1) as segment_percentage
            FROM rfm_segments
            GROUP BY customer_segment
            ORDER BY segment_revenue DESC
        """
        
        rfm_df = pd.read_sql_query(rfm_query, conn)
        
        if rfm_df.empty:
            return "No data available for RFM analysis"
        
        total_customers = rfm_df['customer_count'].sum()
        total_revenue = rfm_df['segment_revenue'].sum()
        
        analysis = f"""
🎯 RFM CUSTOMER SEGMENTATION ANALYSIS
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Total Customers Analyzed: {total_customers:,.0f}
Total Revenue: ${total_revenue:,.2f}

═══════════════════════════════════════════════════════════════

📊 CUSTOMER SEGMENTS BREAKDOWN

"""
        
        for _, segment in rfm_df.iterrows():
            segment_name = segment['customer_segment']
            
            # Define segment strategies
            strategies = {
                'Champions': '🏆 Reward them. They can become advocates.',
                'Loyal Customers': '❤️ Upsell and cross-sell. Keep them engaged.',
                'Potential Loyalists': '⭐ Offer membership/loyalty programs.',
                'New Customers': '🌱 Provide onboarding and early engagement.',
                'Promising': '🚀 Offer free trials and introduce other products.',
                'Need Attention': '⚠️ Make limited time offers. Reactivate them.',
                'About to Sleep': '😴 Share valuable resources. Reconnect.',
                'At Risk': '🚨 Send personalized emails. Offer renewal.',
                'Lost': '💔 Revive interest with relevant content.',
                'Others': '🎯 Personalized approach based on behavior.'
            }
            
            strategy = strategies.get(segment_name, '🎯 Analyze individual behavior.')
            
            analysis += f"""
🏷️ {segment_name.upper()}
├─ Customers: {segment['customer_count']:,.0f} ({segment['segment_percentage']:.1f}%)
├─ Revenue: ${segment['segment_revenue']:,.2f} ({segment['segment_revenue']/total_revenue*100:.1f}% of total)
├─ Avg Recency: {segment['avg_recency']:.0f} days
├─ Avg Frequency: {segment['avg_frequency']:.1f} orders
├─ Avg Monetary: ${segment['avg_monetary']:,.2f}
├─ RFM Scores: R({segment['avg_R_score']:.1f}) F({segment['avg_F_score']:.1f}) M({segment['avg_M_score']:.1f})
└─ Strategy: {strategy}

"""
        
        # Strategic insights
        top_segment = rfm_df.iloc[0]
        champions = rfm_df[rfm_df['customer_segment'] == 'Champions']
        at_risk = rfm_df[rfm_df['customer_segment'] == 'At Risk']
        
        analysis += f"""
🎯 STRATEGIC INSIGHTS

TOP VALUE SEGMENT:
• {top_segment['customer_segment']}: {top_segment['segment_percentage']:.1f}% of customers, {top_segment['segment_revenue']/total_revenue*100:.1f}% of revenue

CUSTOMER HEALTH:
• High Value Customers: {rfm_df[rfm_df['customer_segment'].isin(['Champions', 'Loyal Customers'])]['segment_percentage'].sum():.1f}%
• At Risk Customers: {at_risk['segment_percentage'].sum() if not at_risk.empty else 0:.1f}%
• Growth Potential: {rfm_df[rfm_df['customer_segment'].isin(['Potential Loyalists', 'Promising'])]['segment_percentage'].sum():.1f}%

💡 PRIORITY ACTIONS:

1. RETENTION FOCUS:
   • Target 'Need Attention' and 'At Risk' segments immediately
   • Implement win-back campaigns for these customers

2. GROWTH FOCUS: 
   • Develop 'Potential Loyalists' into 'Loyal Customers'
   • Create upselling campaigns for 'Promising' segment

3. ADVOCACY FOCUS:
   • Leverage 'Champions' for referrals and testimonials
   • Create VIP programs for top segments

4. REVENUE OPTIMIZATION:
   • Focus on high-monetary, low-frequency customers
   • Implement frequency-building campaigns

═══════════════════════════════════════════════════════════════

📈 CAMPAIGN RECOMMENDATIONS:

🎯 Immediate (This Week):
• Send reactivation emails to 'At Risk' customers
• Launch loyalty program for 'Potential Loyalists'

🎯 Short Term (This Month):
• Create VIP benefits for 'Champions'
• Implement cross-sell campaigns for 'Loyal Customers'

🎯 Long Term (Next Quarter):
• Develop customer journey optimization based on RFM movement
• Create predictive models for segment transitions

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        conn.close()
        return analysis
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error running RFM analysis: {e}"


@tool
def run_seasonal_trend_analysis() -> str:
    """
    Runs seasonal trend analysis template to identify business patterns.
    
    Returns:
        Seasonal trend analysis with predictions and recommendations
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        seasonal_query = """
            WITH monthly_trends AS (
                SELECT 
                    EXTRACT(month FROM order_date) as month_num,
                    TO_CHAR(order_date, 'Month') as month_name,
                    EXTRACT(year FROM order_date) as year,
                    COUNT(DISTINCT order_id) as orders,
                    SUM(total_amount) as revenue,
                    COUNT(DISTINCT customer_id) as customers,
                    AVG(total_amount) as avg_order_value
                FROM raw_data.raw_orders
                WHERE order_status NOT IN ('Cancelled', 'Returned')
                    AND order_date >= CURRENT_DATE - INTERVAL '24 months'
                GROUP BY EXTRACT(month FROM order_date), TO_CHAR(order_date, 'Month'), EXTRACT(year FROM order_date)
            ),
            seasonal_averages AS (
                SELECT 
                    month_num,
                    month_name,
                    ROUND(AVG(orders), 0) as avg_orders,
                    ROUND(AVG(revenue), 2) as avg_revenue,
                    ROUND(AVG(customers), 0) as avg_customers,
                    ROUND(AVG(avg_order_value), 2) as avg_aov,
                    ROUND(STDDEV(revenue), 2) as revenue_volatility,
                    COUNT(*) as years_of_data
                FROM monthly_trends
                GROUP BY month_num, month_name
            ),
            seasonal_index AS (
                SELECT *,
                    ROUND((avg_revenue / AVG(avg_revenue) OVER () * 100), 1) as seasonality_index,
                    RANK() OVER (ORDER BY avg_revenue DESC) as revenue_rank
                FROM seasonal_averages
            )
            SELECT * FROM seasonal_index
            ORDER BY month_num
        """
        
        seasonal_df = pd.read_sql_query(seasonal_query, conn)
        
        if seasonal_df.empty:
            return "No data available for seasonal analysis"
        
        # Get current month for comparison
        current_month = datetime.now().month
        current_month_data = seasonal_df[seasonal_df['month_num'] == current_month]
        
        analysis = f"""
🌟 SEASONAL BUSINESS TREND ANALYSIS
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Analysis Period: 24 months of historical data

═══════════════════════════════════════════════════════════════

📊 MONTHLY PERFORMANCE PATTERNS

"""
        
        for _, month in seasonal_df.iterrows():
            month_name = month['month_name'].strip()
            seasonality = "🔥 Peak" if month['seasonality_index'] > 120 else "📈 High" if month['seasonality_index'] > 110 else "➡️ Average" if month['seasonality_index'] > 90 else "📉 Low"
            
            analysis += f"""
📅 {month_name.upper()}
├─ Seasonality Index: {month['seasonality_index']}% {seasonality}
├─ Average Revenue: ${month['avg_revenue']:,.2f} (Rank #{int(month['revenue_rank'])})
├─ Average Orders: {month['avg_orders']:,.0f}
├─ Average Customers: {month['avg_customers']:,.0f} 
├─ Average AOV: ${month['avg_aov']:,.2f}
└─ Revenue Volatility: ${month['revenue_volatility']:,.2f}

"""
        
        # Identify patterns
        peak_months = seasonal_df[seasonal_df['seasonality_index'] > 115].sort_values('seasonality_index', ascending=False)
        low_months = seasonal_df[seasonal_df['seasonality_index'] < 85].sort_values('seasonality_index', ascending=True)
        
        analysis += f"""
🎯 SEASONAL INSIGHTS

PEAK PERFORMANCE MONTHS:"""
        
        for _, month in peak_months.head(3).iterrows():
            analysis += f"""
• {month['month_name'].strip()}: {month['seasonality_index']}% of average (${month['avg_revenue']:,.2f})"""
        
        analysis += f"""

LOW PERFORMANCE MONTHS:"""
        
        for _, month in low_months.head(3).iterrows():
            analysis += f"""
• {month['month_name'].strip()}: {month['seasonality_index']}% of average (${month['avg_revenue']:,.2f})"""
        
        # Current month analysis
        if not current_month_data.empty:
            current_data = current_month_data.iloc[0]
            analysis += f"""

CURRENT MONTH CONTEXT:
• {current_data['month_name'].strip()} Performance: {current_data['seasonality_index']}% of average
• Expected Revenue: ${current_data['avg_revenue']:,.2f}
• Seasonal Classification: {'Peak Season' if current_data['seasonality_index'] > 115 else 'High Season' if current_data['seasonality_index'] > 105 else 'Average Season' if current_data['seasonality_index'] > 95 else 'Low Season'}
"""
        
        # Business recommendations
        analysis += f"""

💡 STRATEGIC RECOMMENDATIONS

🎯 INVENTORY PLANNING:
• Stock up before: {', '.join(peak_months.head(2)['month_name'].str.strip().tolist())}
• Reduce inventory during: {', '.join(low_months.head(2)['month_name'].str.strip().tolist())}

🎯 MARKETING CALENDAR:
• Boost campaigns in: {', '.join([month.strip() for month in low_months.head(2)['month_name']])}
• Prepare for demand in: {', '.join([month.strip() for month in peak_months.head(2)['month_name']])}

🎯 FINANCIAL PLANNING:
• Expect higher revenue: {', '.join([month.strip() for month in peak_months.head(3)['month_name']])}
• Plan for lower cash flow: {', '.join([month.strip() for month in low_months.head(2)['month_name']])}

🎯 OPERATIONAL READINESS:
• Scale staff for: Peak months ({peak_months.iloc[0]['month_name'].strip()}, {peak_months.iloc[1]['month_name'].strip() if len(peak_months) > 1 else 'N/A'})
• Optimize costs during: Low months ({low_months.iloc[0]['month_name'].strip()}, {low_months.iloc[1]['month_name'].strip() if len(low_months) > 1 else 'N/A'})

📈 GROWTH OPPORTUNITIES:
• Target growth in traditionally low months with special campaigns
• Maintain momentum during peak seasons with capacity planning
• Use seasonal patterns for accurate forecasting and budgeting

═══════════════════════════════════════════════════════════════

🔮 SEASONAL FORECAST:
Based on historical patterns, prepare for business fluctuations and optimize operations accordingly.
Use this data for quarterly planning and annual budget preparation.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        conn.close()
        return analysis
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error running seasonal trend analysis: {e}"


@tool
def run_competitive_benchmarking() -> str:
    """
    Runs competitive benchmarking analysis using internal performance metrics.
    
    Returns:
        Competitive positioning analysis with industry benchmarks
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Calculate key business metrics for benchmarking
        benchmark_query = """
            WITH business_metrics AS (
                SELECT 
                    COUNT(DISTINCT o.customer_id) as total_customers,
                    SUM(o.total_amount) as total_revenue,
                    COUNT(DISTINCT o.order_id) as total_orders,
                    AVG(o.total_amount) as avg_order_value,
                    COUNT(DISTINCT CASE WHEN o.order_date >= CURRENT_DATE - INTERVAL '30 days' 
                        THEN o.customer_id END) as monthly_active_customers,
                    SUM(CASE WHEN o.order_date >= CURRENT_DATE - INTERVAL '30 days' 
                        THEN o.total_amount ELSE 0 END) as monthly_revenue
                FROM raw_data.raw_orders o
                WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                    AND o.order_date >= CURRENT_DATE - INTERVAL '12 months'
            ),
            customer_metrics AS (
                SELECT 
                    COUNT(DISTINCT c.country_code) as markets_served,
                    AVG(customer_orders.order_count) as avg_orders_per_customer,
                    AVG(customer_orders.customer_lifetime_value) as avg_clv
                FROM raw_data.raw_customers c
                JOIN (
                    SELECT 
                        customer_id,
                        COUNT(*) as order_count,
                        SUM(total_amount) as customer_lifetime_value
                    FROM raw_data.raw_orders
                    WHERE order_status NOT IN ('Cancelled', 'Returned')
                        AND order_date >= CURRENT_DATE - INTERVAL '12 months'
                    GROUP BY customer_id
                ) customer_orders ON c.customer_id = customer_orders.customer_id
            ),
            product_metrics AS (
                SELECT 
                    COUNT(DISTINCT p.category) as product_categories,
                    COUNT(DISTINCT p.product_id) as total_products,
                    AVG(product_performance.revenue_per_product) as avg_revenue_per_product
                FROM raw_data.raw_products p
                JOIN (
                    SELECT 
                        od.product_id,
                        SUM(od.line_total) as revenue_per_product
                    FROM raw_data.raw_order_details od
                    JOIN raw_data.raw_orders o ON od.order_id = o.order_id
                    WHERE o.order_status NOT IN ('Cancelled', 'Returned')
                        AND o.order_date >= CURRENT_DATE - INTERVAL '12 months'
                    GROUP BY od.product_id
                ) product_performance ON p.product_id = product_performance.product_id
            )
            SELECT 
                bm.*,
                cm.*,
                pm.*,
                ROUND((bm.monthly_revenue / bm.monthly_active_customers), 2) as revenue_per_active_customer,
                ROUND((bm.total_orders::float / bm.total_customers), 2) as orders_per_customer
            FROM business_metrics bm
            CROSS JOIN customer_metrics cm
            CROSS JOIN product_metrics pm
        """
        
        benchmark_df = pd.read_sql_query(benchmark_query, conn)
        
        if benchmark_df.empty:
            return "No data available for benchmarking analysis"
        
        data = benchmark_df.iloc[0]
        
        # Industry benchmark ranges (simplified for demo)
        benchmarks = {
            'avg_order_value': {'excellent': 150, 'good': 75, 'average': 50},
            'orders_per_customer': {'excellent': 4, 'good': 2.5, 'average': 1.5},
            'avg_clv': {'excellent': 500, 'good': 250, 'average': 100},
            'revenue_per_active_customer': {'excellent': 200, 'good': 100, 'average': 50}
        }
        
        def get_performance_rating(value, metric):
            bench = benchmarks.get(metric, {})
            if value >= bench.get('excellent', float('inf')):
                return '🏅 EXCELLENT'
            elif value >= bench.get('good', float('inf')):
                return '🎯 GOOD'
            elif value >= bench.get('average', float('inf')):
                return '📊 AVERAGE'
            else:
                return '🔴 BELOW AVERAGE'
        
        analysis = f"""
🏆 COMPETITIVE BENCHMARKING ANALYSIS
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Analysis Period: Last 12 months

═══════════════════════════════════════════════════════════════

📊 BUSINESS PERFORMANCE SCORECARD

REVENUE METRICS:
├─ Total Revenue: ${data['total_revenue']:,.2f}
├─ Monthly Revenue: ${data['monthly_revenue']:,.2f}
├─ Average Order Value: ${data['avg_order_value']:,.2f} {get_performance_rating(data['avg_order_value'], 'avg_order_value')}
└─ Revenue/Active Customer: ${data['revenue_per_active_customer']:,.2f} {get_performance_rating(data['revenue_per_active_customer'], 'revenue_per_active_customer')}

CUSTOMER METRICS:
├─ Total Customers: {data['total_customers']:,.0f}
├─ Monthly Active: {data['monthly_active_customers']:,.0f}
├─ Orders per Customer: {data['orders_per_customer']:.2f} {get_performance_rating(data['orders_per_customer'], 'orders_per_customer')}
├─ Average CLV: ${data['avg_clv']:,.2f} {get_performance_rating(data['avg_clv'], 'avg_clv')}
└─ Markets Served: {data['markets_served']} countries

PRODUCT PORTFOLIO:
├─ Product Categories: {data['product_categories']}
├─ Total Products: {data['total_products']:,.0f}
├─ Revenue/Product: ${data['avg_revenue_per_product']:,.2f}
└─ Portfolio Diversity: {'🟢 Diversified' if data['product_categories'] > 5 else '🟡 Focused'}

═══════════════════════════════════════════════════════════════

🎯 COMPETITIVE POSITIONING ANALYSIS

MARKET POSITION:
• Business Scale: {'🏅 Enterprise' if data['total_revenue'] > 1000000 else '🎯 Growth Stage' if data['total_revenue'] > 500000 else '🌱 Emerging'}
• Customer Base: {'🏅 Large Scale' if data['total_customers'] > 10000 else '🎯 Mid-Market' if data['total_customers'] > 5000 else '🌱 Small-Medium'}
• Geographic Reach: {'🌍 Global' if data['markets_served'] > 20 else '🌎 Regional' if data['markets_served'] > 10 else '🏠 Domestic'}

PERFORMANCE BENCHMARKS:

💰 REVENUE EFFICIENCY:
• AOV Performance: {get_performance_rating(data['avg_order_value'], 'avg_order_value')}
  Industry Range: $50 (Average) | $75 (Good) | $150+ (Excellent)
  Your Performance: ${data['avg_order_value']:.2f}

👥 CUSTOMER ENGAGEMENT:
• Purchase Frequency: {get_performance_rating(data['orders_per_customer'], 'orders_per_customer')} 
  Industry Range: 1.5 (Average) | 2.5 (Good) | 4+ (Excellent)
  Your Performance: {data['orders_per_customer']:.2f} orders/customer

💎 CUSTOMER VALUE:
• Customer Lifetime Value: {get_performance_rating(data['avg_clv'], 'avg_clv')}
  Industry Range: $100 (Average) | $250 (Good) | $500+ (Excellent)  
  Your Performance: ${data['avg_clv']:.2f}

═══════════════════════════════════════════════════════════════

🚀 COMPETITIVE ADVANTAGES

STRENGTHS:"""
        
        strengths = []
        improvements = []
        
        if data['avg_order_value'] >= benchmarks['avg_order_value']['good']:
            strengths.append('High Average Order Value - Premium positioning')
        else:
            improvements.append('Increase Average Order Value through bundling/upselling')
            
        if data['orders_per_customer'] >= benchmarks['orders_per_customer']['good']:
            strengths.append('Strong Customer Loyalty - High repeat purchase rate')
        else:
            improvements.append('Improve customer retention and repeat purchases')
            
        if data['avg_clv'] >= benchmarks['avg_clv']['good']:
            strengths.append('High Customer Lifetime Value - Sustainable growth')
        else:
            improvements.append('Focus on increasing customer lifetime value')
            
        if data['markets_served'] > 10:
            strengths.append('Strong geographic diversification')
        else:
            improvements.append('Consider geographic expansion opportunities')
        
        for strength in strengths[:3]:
            analysis += f"\n• ✅ {strength}"
        
        analysis += f"\n\nIMPROVEMENT OPPORTUNITIES:"
        
        for improvement in improvements[:3]:
            analysis += f"\n• 🎯 {improvement}"
        
        # Strategic recommendations
        overall_score = sum([
            1 if data['avg_order_value'] >= benchmarks['avg_order_value']['good'] else 0,
            1 if data['orders_per_customer'] >= benchmarks['orders_per_customer']['good'] else 0,
            1 if data['avg_clv'] >= benchmarks['avg_clv']['good'] else 0,
            1 if data['revenue_per_active_customer'] >= benchmarks['revenue_per_active_customer']['good'] else 0
        ])
        
        competitive_position = '🏅 MARKET LEADER' if overall_score >= 3 else '🎯 STRONG COMPETITOR' if overall_score >= 2 else '🚀 GROWTH OPPORTUNITY'
        
        analysis += f"""

═══════════════════════════════════════════════════════════════

🎯 STRATEGIC RECOMMENDATIONS

OVERALL COMPETITIVE POSITION: {competitive_position}
Performance Score: {overall_score}/4 key metrics above industry 'Good' threshold

PRIORITY ACTIONS:
1. {improvements[0] if improvements else 'Maintain competitive advantages'}
2. {improvements[1] if len(improvements) > 1 else 'Scale successful strategies'}  
3. {improvements[2] if len(improvements) > 2 else 'Explore new market opportunities'}

INVESTMENT FOCUS:
• Technology: {'Scale infrastructure' if data['total_customers'] > 5000 else 'Optimize operations'}
• Marketing: {'Brand building' if overall_score >= 3 else 'Performance marketing'}
• Product: {'Premium features' if data['avg_order_value'] > 100 else 'Value optimization'}

COMPETITIVE STRATEGY:
• Market Position: {'Defend leadership' if overall_score >= 3 else 'Aggressive growth' if overall_score >= 2 else 'Market penetration'}
• Pricing Strategy: {'Premium positioning' if data['avg_order_value'] > 100 else 'Value-based pricing'}
• Growth Strategy: {'Market expansion' if overall_score >= 3 else 'Market share growth'}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 Next Steps: Use this analysis for strategic planning, investor presentations, and competitive positioning decisions.
"""
        
        conn.close()
        return analysis
        
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        return f"Error running competitive benchmarking: {e}"