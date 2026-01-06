import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import random

# Page configuration
st.set_page_config(
    page_title="Netflix Analytics Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
    }
    h1 {
        color: #E50914;
        font-weight: bold;
    }
    h2, h3 {
        color: #221f1f;
    }
    </style>
    """, unsafe_allow_html=True)

# Generate synthetic data
@st.cache_data
def generate_sample_data():
    np.random.seed(42)
    random.seed(42)
    
    # Subscribers
    n_subscribers = 10000
    countries = ['USA', 'UK', 'Canada', 'Germany', 'France', 'India', 'Brazil', 'Australia']
    age_groups = ['18-24', '25-34', '35-44', '45+']
    device_types = ['Mobile', 'TV', 'Tablet', 'Web']
    
    subscribers = pd.DataFrame({
        'subscriber_id': [f'SUB{str(i).zfill(6)}' for i in range(n_subscribers)],
        'signup_date': pd.date_range(start='2022-01-01', periods=n_subscribers, freq='4H'),
        'country': np.random.choice(countries, n_subscribers, p=[0.3, 0.15, 0.1, 0.1, 0.1, 0.1, 0.1, 0.05]),
        'age_group': np.random.choice(age_groups, n_subscribers, p=[0.2, 0.35, 0.25, 0.2]),
        'device_type': np.random.choice(device_types, n_subscribers, p=[0.3, 0.4, 0.15, 0.15]),
        'status': np.random.choice(['Active', 'Churned'], n_subscribers, p=[0.85, 0.15])
    })
    
    # Subscriptions
    plan_types = ['Mobile', 'Basic', 'Standard', 'Premium']
    plan_prices = {'Mobile': 5.99, 'Basic': 9.99, 'Standard': 14.99, 'Premium': 19.99}
    
    subscriptions = []
    for idx, sub in subscribers.iterrows():
        plan = np.random.choice(plan_types, p=[0.15, 0.25, 0.35, 0.25])
        start = sub['signup_date']
        end = None if sub['status'] == 'Active' else start + timedelta(days=np.random.randint(30, 730))
        
        subscriptions.append({
            'subscription_id': f'SUBS{str(idx).zfill(6)}',
            'subscriber_id': sub['subscriber_id'],
            'plan_type': plan,
            'monthly_price': plan_prices[plan],
            'start_date': start,
            'end_date': end,
            'payment_status': np.random.choice(['Paid', 'Failed'], p=[0.95, 0.05])
        })
    
    subscriptions_df = pd.DataFrame(subscriptions)
    
    # Viewing Activity
    genres = ['Action', 'Comedy', 'Drama', 'Documentary', 'Thriller', 'Romance', 'Sci-Fi', 'Horror']
    
    viewing_activity = []
    for idx in range(50000):
        sub_id = np.random.choice(subscribers['subscriber_id'])
        viewing_activity.append({
            'activity_id': f'ACT{str(idx).zfill(7)}',
            'subscriber_id': sub_id,
            'content_id': f'CNT{np.random.randint(1000, 9999)}',
            'genre': np.random.choice(genres),
            'watch_time_minutes': np.random.randint(5, 180),
            'session_date': pd.Timestamp('2023-01-01') + timedelta(days=np.random.randint(0, 730)),
            'completed': np.random.choice([True, False], p=[0.6, 0.4])
        })
    
    viewing_df = pd.DataFrame(viewing_activity)
    
    # Marketing Touchpoints
    channels = ['Social Media', 'Email', 'Display Ads', 'Search Ads', 'In-App', 'Referral']
    campaigns = ['Summer Special', 'Premium Upgrade', 'New Releases', 'Win-back', 'Holiday Promo']
    
    marketing = []
    for idx in range(30000):
        channel = np.random.choice(channels)
        cost_per_click = {'Social Media': 0.5, 'Email': 0.1, 'Display Ads': 1.2, 
                         'Search Ads': 2.0, 'In-App': 0.3, 'Referral': 0.0}
        
        marketing.append({
            'touchpoint_id': f'MKT{str(idx).zfill(7)}',
            'subscriber_id': np.random.choice(subscribers['subscriber_id']),
            'channel': channel,
            'campaign': np.random.choice(campaigns),
            'touchpoint_date': pd.Timestamp('2022-01-01') + timedelta(days=np.random.randint(0, 730)),
            'converted': np.random.choice([True, False], p=[0.3, 0.7]),
            'cost': cost_per_click[channel]
        })
    
    marketing_df = pd.DataFrame(marketing)
    
    return subscribers, subscriptions_df, viewing_df, marketing_df

# Load data
subscribers, subscriptions, viewing_activity, marketing = generate_sample_data()

# Sidebar
st.sidebar.title("🎬 Netflix Analytics")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate to:",
    ["📊 Executive Summary", "📈 Marketing Analytics", "👥 Customer Retention", 
     "🎯 Engagement Analysis", "💰 Revenue Insights"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Filters")

# Date filter
date_range = st.sidebar.date_input(
    "Date Range",
    value=(subscriptions['start_date'].min(), subscriptions['start_date'].max()),
    min_value=subscriptions['start_date'].min(),
    max_value=subscriptions['start_date'].max()
)

# Country filter
countries = st.sidebar.multiselect(
    "Country",
    options=subscribers['country'].unique(),
    default=subscribers['country'].unique()
)

# Plan filter
plans = st.sidebar.multiselect(
    "Plan Type",
    options=subscriptions['plan_type'].unique(),
    default=subscriptions['plan_type'].unique()
)

# Filter data
filtered_subscribers = subscribers[subscribers['country'].isin(countries)]
filtered_subscriptions = subscriptions[
    (subscriptions['plan_type'].isin(plans)) &
    (subscriptions['start_date'] >= pd.Timestamp(date_range[0])) &
    (subscriptions['start_date'] <= pd.Timestamp(date_range[1]))
]

# Merge for analysis
merged_data = filtered_subscribers.merge(filtered_subscriptions, on='subscriber_id')

# PAGE 1: EXECUTIVE SUMMARY
if page == "📊 Executive Summary":
    st.title("📊 Executive Summary Dashboard")
    st.markdown("### Key Performance Indicators")
    
    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_subs = len(filtered_subscribers)
        st.metric("Total Subscribers", f"{total_subs:,}")
    
    with col2:
        active_subs = len(filtered_subscribers[filtered_subscribers['status'] == 'Active'])
        st.metric("Active Subscribers", f"{active_subs:,}")
    
    with col3:
        churn_rate = (len(filtered_subscribers[filtered_subscribers['status'] == 'Churned']) / len(filtered_subscribers)) * 100
        st.metric("Churn Rate", f"{churn_rate:.1f}%", delta="-2.3%", delta_color="inverse")
    
    with col4:
        avg_revenue = filtered_subscriptions['monthly_price'].mean()
        st.metric("Avg Revenue Per User", f"${avg_revenue:.2f}", delta="+$1.20")
    
    st.markdown("---")
    
    # Two columns for charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Subscriber Growth Trend")
        growth_data = merged_data.groupby(merged_data['start_date'].dt.to_period('M')).size().reset_index(name='count')
        growth_data['start_date'] = growth_data['start_date'].astype(str)
        
        fig = px.line(growth_data, x='start_date', y='count', 
                     labels={'start_date': 'Month', 'count': 'New Subscribers'},
                     template='plotly_white')
        fig.update_traces(line_color='#E50914', line_width=3)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Subscriber Distribution by Plan")
        plan_dist = filtered_subscriptions['plan_type'].value_counts().reset_index()
        plan_dist.columns = ['plan_type', 'count']
        
        fig = px.pie(plan_dist, values='count', names='plan_type',
                    color_discrete_sequence=['#E50914', '#B20710', '#831010', '#564d4d'])
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("#### Geographic Distribution")
        geo_data = filtered_subscribers['country'].value_counts().reset_index()
        geo_data.columns = ['country', 'count']
        
        fig = px.bar(geo_data.head(8), x='country', y='count',
                    labels={'country': 'Country', 'count': 'Subscribers'},
                    template='plotly_white', color='count',
                    color_continuous_scale=['#831010', '#E50914'])
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.markdown("#### Status Overview")
        status_data = filtered_subscribers['status'].value_counts().reset_index()
        status_data.columns = ['status', 'count']
        
        fig = px.bar(status_data, x='status', y='count',
                    labels={'status': 'Status', 'count': 'Count'},
                    template='plotly_white',
                    color='status',
                    color_discrete_map={'Active': '#00AA00', 'Churned': '#E50914'})
        st.plotly_chart(fig, use_container_width=True)

# PAGE 2: MARKETING ANALYTICS
elif page == "📈 Marketing Analytics":
    st.title("📈 Marketing Analytics")
    st.markdown("### Campaign Performance & Channel Effectiveness")
    
    # Marketing metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_cost = marketing['cost'].sum()
    conversions = marketing['converted'].sum()
    cpa = total_cost / conversions if conversions > 0 else 0
    conversion_rate = (conversions / len(marketing)) * 100
    
    with col1:
        st.metric("Total Marketing Spend", f"${total_cost:,.0f}")
    
    with col2:
        st.metric("Total Conversions", f"{conversions:,}")
    
    with col3:
        st.metric("Cost Per Acquisition", f"${cpa:.2f}")
    
    with col4:
        st.metric("Conversion Rate", f"{conversion_rate:.1f}%")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Performance by Channel")
        channel_perf = marketing.groupby('channel').agg({
            'converted': 'sum',
            'cost': 'sum',
            'touchpoint_id': 'count'
        }).reset_index()
        channel_perf.columns = ['channel', 'conversions', 'cost', 'touchpoints']
        channel_perf['cpa'] = channel_perf['cost'] / channel_perf['conversions']
        channel_perf['conversion_rate'] = (channel_perf['conversions'] / channel_perf['touchpoints']) * 100
        
        fig = px.bar(channel_perf, x='channel', y='conversions',
                    labels={'channel': 'Channel', 'conversions': 'Conversions'},
                    template='plotly_white', color='conversion_rate',
                    color_continuous_scale='Reds')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Campaign Performance")
        campaign_perf = marketing.groupby('campaign').agg({
            'converted': 'sum',
            'cost': 'sum'
        }).reset_index()
        campaign_perf.columns = ['campaign', 'conversions', 'cost']
        
        fig = px.scatter(campaign_perf, x='cost', y='conversions', size='conversions',
                        text='campaign', labels={'cost': 'Total Cost ($)', 'conversions': 'Conversions'},
                        template='plotly_white', color='conversions',
                        color_continuous_scale='Reds')
        fig.update_traces(textposition='top center')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("#### Channel Performance Metrics Table")
    st.dataframe(channel_perf.style.format({
        'conversions': '{:,.0f}',
        'cost': '${:,.2f}',
        'touchpoints': '{:,.0f}',
        'cpa': '${:.2f}',
        'conversion_rate': '{:.2f}%'
    }), use_container_width=True)

# PAGE 3: CUSTOMER RETENTION
elif page == "👥 Customer Retention":
    st.title("👥 Customer Retention Analysis")
    st.markdown("### Churn Patterns & Retention Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_churned = len(filtered_subscribers[filtered_subscribers['status'] == 'Churned'])
    retention_rate = 100 - churn_rate
    avg_tenure = (pd.Timestamp.now() - merged_data['signup_date']).dt.days.mean()
    
    with col1:
        st.metric("Total Churned", f"{total_churned:,}")
    
    with col2:
        st.metric("Churn Rate", f"{churn_rate:.1f}%")
    
    with col3:
        st.metric("Retention Rate", f"{retention_rate:.1f}%")
    
    with col4:
        st.metric("Avg Tenure (Days)", f"{avg_tenure:.0f}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Churn by Plan Type")
        churn_by_plan = merged_data.groupby('plan_type')['status'].apply(
            lambda x: (x == 'Churned').sum() / len(x) * 100
        ).reset_index()
        churn_by_plan.columns = ['plan_type', 'churn_rate']
        
        fig = px.bar(churn_by_plan, x='plan_type', y='churn_rate',
                    labels={'plan_type': 'Plan Type', 'churn_rate': 'Churn Rate (%)'},
                    template='plotly_white', color='churn_rate',
                    color_continuous_scale='Reds')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Churn by Country")
        churn_by_country = filtered_subscribers.groupby('country')['status'].apply(
            lambda x: (x == 'Churned').sum() / len(x) * 100
        ).reset_index().sort_values('status', ascending=False).head(8)
        churn_by_country.columns = ['country', 'churn_rate']
        
        fig = px.bar(churn_by_country, x='country', y='churn_rate',
                    labels={'country': 'Country', 'churn_rate': 'Churn Rate (%)'},
                    template='plotly_white', color='churn_rate',
                    color_continuous_scale='Reds')
        st.plotly_chart(fig, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("#### Churn by Age Group")
        churn_by_age = filtered_subscribers.groupby('age_group')['status'].apply(
            lambda x: (x == 'Churned').sum() / len(x) * 100
        ).reset_index()
        churn_by_age.columns = ['age_group', 'churn_rate']
        
        fig = px.pie(churn_by_age, values='churn_rate', names='age_group',
                    color_discrete_sequence=['#E50914', '#B20710', '#831010', '#564d4d'])
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.markdown("#### Churn by Device Type")
        churn_by_device = filtered_subscribers.groupby('device_type')['status'].apply(
            lambda x: (x == 'Churned').sum() / len(x) * 100
        ).reset_index()
        churn_by_device.columns = ['device_type', 'churn_rate']
        
        fig = px.bar(churn_by_device, x='device_type', y='churn_rate',
                    labels={'device_type': 'Device Type', 'churn_rate': 'Churn Rate (%)'},
                    template='plotly_white', color='churn_rate',
                    color_continuous_scale='Reds')
        st.plotly_chart(fig, use_container_width=True)

# PAGE 4: ENGAGEMENT ANALYSIS
elif page == "🎯 Engagement Analysis":
    st.title("🎯 Engagement Analysis")
    st.markdown("### Content Consumption & Viewing Patterns")
    
    # Engagement metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_watch_time = viewing_activity['watch_time_minutes'].sum()
    avg_watch_time = viewing_activity['watch_time_minutes'].mean()
    completion_rate = (viewing_activity['completed'].sum() / len(viewing_activity)) * 100
    total_sessions = len(viewing_activity)
    
    with col1:
        st.metric("Total Watch Time", f"{total_watch_time/60000:.1f}K hrs")
    
    with col2:
        st.metric("Avg Watch Time", f"{avg_watch_time:.0f} min")
    
    with col3:
        st.metric("Completion Rate", f"{completion_rate:.1f}%")
    
    with col4:
        st.metric("Total Sessions", f"{total_sessions:,}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Watch Time by Genre")
        genre_watch = viewing_activity.groupby('genre')['watch_time_minutes'].sum().reset_index()
        genre_watch = genre_watch.sort_values('watch_time_minutes', ascending=False)
        
        fig = px.bar(genre_watch, x='genre', y='watch_time_minutes',
                    labels={'genre': 'Genre', 'watch_time_minutes': 'Total Watch Time (min)'},
                    template='plotly_white', color='watch_time_minutes',
                    color_continuous_scale='Reds')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Content Completion by Genre")
        genre_completion = viewing_activity.groupby('genre')['completed'].apply(
            lambda x: (x.sum() / len(x)) * 100
        ).reset_index()
        genre_completion.columns = ['genre', 'completion_rate']
        
        fig = px.bar(genre_completion, x='genre', y='completion_rate',
                    labels={'genre': 'Genre', 'completion_rate': 'Completion Rate (%)'},
                    template='plotly_white', color='completion_rate',
                    color_continuous_scale='Greens')
        st.plotly_chart(fig, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("#### Viewing Activity Over Time")
        viewing_activity['month'] = pd.to_datetime(viewing_activity['session_date']).dt.to_period('M')
        monthly_views = viewing_activity.groupby('month').size().reset_index(name='sessions')
        monthly_views['month'] = monthly_views['month'].astype(str)
        
        fig = px.line(monthly_views, x='month', y='sessions',
                     labels={'month': 'Month', 'sessions': 'Total Sessions'},
                     template='plotly_white')
        fig.update_traces(line_color='#E50914', line_width=3)
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.markdown("#### Genre Popularity")
        genre_popularity = viewing_activity['genre'].value_counts().reset_index()
        genre_popularity.columns = ['genre', 'views']
        
        fig = px.pie(genre_popularity, values='views', names='genre',
                    color_discrete_sequence=px.colors.sequential.Reds[::-1])
        st.plotly_chart(fig, use_container_width=True)

# PAGE 5: REVENUE INSIGHTS
elif page == "💰 Revenue Insights":
    st.title("💰 Revenue Insights")
    st.markdown("### Revenue Analysis & Customer Lifetime Value")
    
    # Revenue metrics
    col1, col2, col3, col4 = st.columns(4)
    
    monthly_revenue = filtered_subscriptions[filtered_subscriptions['payment_status'] == 'Paid']['monthly_price'].sum()
    arpu = filtered_subscriptions['monthly_price'].mean()
    
    # Calculate CLV (simplified: ARPU * average tenure in months)
    avg_tenure_months = avg_tenure / 30
    clv = arpu * avg_tenure_months
    
    premium_revenue = filtered_subscriptions[filtered_subscriptions['plan_type'] == 'Premium']['monthly_price'].sum()
    
    with col1:
        st.metric("Monthly Revenue", f"${monthly_revenue:,.0f}")
    
    with col2:
        st.metric("ARPU", f"${arpu:.2f}")
    
    with col3:
        st.metric("Customer Lifetime Value", f"${clv:.2f}")
    
    with col4:
        st.metric("Premium Plan Revenue", f"${premium_revenue:,.0f}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Revenue by Plan Type")
        revenue_by_plan = filtered_subscriptions.groupby('plan_type')['monthly_price'].sum().reset_index()
        revenue_by_plan = revenue_by_plan.sort_values('monthly_price', ascending=False)
        
        fig = px.bar(revenue_by_plan, x='plan_type', y='monthly_price',
                    labels={'plan_type': 'Plan Type', 'monthly_price': 'Total Revenue ($)'},
                    template='plotly_white', color='monthly_price',
                    color_continuous_scale='Greens')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Revenue Trend Over Time")
        revenue_trend = merged_data.groupby(merged_data['start_date'].dt.to_period('M'))['monthly_price'].sum().reset_index()
        revenue_trend['start_date'] = revenue_trend['start_date'].astype(str)
        
        fig = px.area(revenue_trend, x='start_date', y='monthly_price',
                     labels={'start_date': 'Month', 'monthly_price': 'Revenue ($)'},
                     template='plotly_white')
        fig.update_traces(line_color='#00AA00', fillcolor='rgba(0, 170, 0, 0.3)')
        st.plotly_chart(fig, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("#### ARPU by Country")
        arpu_country = merged_data.groupby('country')['monthly_price'].mean().reset_index()
        arpu_country = arpu_country.sort_values('monthly_price', ascending=False).head(8)
        
        fig = px.bar(arpu_country, x='country', y='monthly_price',
                    labels={'country': 'Country', 'monthly_price': 'ARPU ($)'},
                    template='plotly_white', color='monthly_price',
                    color_continuous_scale='Greens')
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.markdown("#### Payment Status Distribution")
        payment_status = filtered_subscriptions.groupby('payment_status')['monthly_price'].sum().reset_index()
        
        fig = px.pie(payment_status, values='monthly_price', names='payment_status',
                    color_discrete_map={'Paid': '#00AA00', 'Failed': '#E50914'})
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("#### Revenue Summary Table")
    summary_df = filtered_subscriptions.groupby('plan_type').agg({
        'monthly_price': ['sum', 'mean', 'count']
    }).reset_index()
    summary_df.columns = ['Plan Type', 'Total Revenue', 'Avg Price', 'Subscribers']
    
    st.dataframe(summary_df.style.format({
        'Total Revenue': '${:,.2f}',
        'Avg Price': '${:.2f}',
        'Subscribers': '{:,.0f}'
    }), use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Netflix Marketing & Customer Retention Analytics Dashboard | Data as of January 2026</p>
    </div>
    """, unsafe_allow_html=True)