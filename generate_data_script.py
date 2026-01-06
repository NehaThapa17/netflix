import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)

print("Generating Netflix Analytics Synthetic Data...")
print("=" * 60)

# ===========================
# 1. SUBSCRIBERS TABLE
# ===========================
print("\n1. Generating SUBSCRIBERS table...")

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

print(f"   ✓ Generated {len(subscribers):,} subscribers")
print(f"   ✓ Date range: {subscribers['signup_date'].min()} to {subscribers['signup_date'].max()}")
print(f"   ✓ Active: {(subscribers['status']=='Active').sum():,} | Churned: {(subscribers['status']=='Churned').sum():,}")

# ===========================
# 2. SUBSCRIPTIONS TABLE
# ===========================
print("\n2. Generating SUBSCRIPTIONS table...")

plan_types = ['Mobile', 'Basic', 'Standard', 'Premium']
plan_prices = {'Mobile': 5.99, 'Basic': 9.99, 'Standard': 14.99, 'Premium': 19.99}

subscriptions = []
for idx, sub in subscribers.iterrows():
    plan = np.random.choice(plan_types, p=[0.15, 0.25, 0.35, 0.25])
    start = sub['signup_date']
    
    # If churned, set end date
    if sub['status'] == 'Churned':
        days_active = np.random.randint(30, 730)
        end = start + timedelta(days=days_active)
    else:
        end = None
    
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

print(f"   ✓ Generated {len(subscriptions_df):,} subscriptions")
print(f"   ✓ Plan distribution:")
for plan in plan_types:
    count = (subscriptions_df['plan_type'] == plan).sum()
    print(f"      - {plan}: {count:,} ({count/len(subscriptions_df)*100:.1f}%)")

# ===========================
# 3. VIEWING_ACTIVITY TABLE
# ===========================
print("\n3. Generating VIEWING_ACTIVITY table...")

genres = ['Action', 'Comedy', 'Drama', 'Documentary', 'Thriller', 'Romance', 'Sci-Fi', 'Horror']
n_viewing_records = 50000

viewing_activity = []
for idx in range(n_viewing_records):
    sub_id = np.random.choice(subscribers['subscriber_id'])
    genre = np.random.choice(genres)
    
    # More watch time for certain genres
    if genre in ['Drama', 'Action', 'Thriller']:
        watch_time = np.random.randint(30, 180)
    else:
        watch_time = np.random.randint(5, 120)
    
    viewing_activity.append({
        'activity_id': f'ACT{str(idx).zfill(7)}',
        'subscriber_id': sub_id,
        'content_id': f'CNT{np.random.randint(1000, 9999)}',
        'genre': genre,
        'watch_time_minutes': watch_time,
        'session_date': pd.Timestamp('2023-01-01') + timedelta(days=np.random.randint(0, 730)),
        'completed': np.random.choice([True, False], p=[0.6, 0.4])
    })

viewing_df = pd.DataFrame(viewing_activity)

print(f"   ✓ Generated {len(viewing_df):,} viewing records")
print(f"   ✓ Total watch time: {viewing_df['watch_time_minutes'].sum()/60:,.0f} hours")
print(f"   ✓ Avg watch time per session: {viewing_df['watch_time_minutes'].mean():.1f} minutes")
print(f"   ✓ Completion rate: {viewing_df['completed'].mean()*100:.1f}%")

# ===========================
# 4. MARKETING_TOUCHPOINTS TABLE
# ===========================
print("\n4. Generating MARKETING_TOUCHPOINTS table...")

channels = ['Social Media', 'Email', 'Display Ads', 'Search Ads', 'In-App', 'Referral']
campaigns = ['Summer Special', 'Premium Upgrade', 'New Releases', 'Win-back', 'Holiday Promo']

# Different costs and conversion rates per channel
channel_costs = {
    'Social Media': 0.5,
    'Email': 0.1,
    'Display Ads': 1.2,
    'Search Ads': 2.0,
    'In-App': 0.3,
    'Referral': 0.0
}

channel_conversion_rates = {
    'Social Media': 0.25,
    'Email': 0.35,
    'Display Ads': 0.20,
    'Search Ads': 0.40,
    'In-App': 0.45,
    'Referral': 0.50
}

n_marketing_records = 30000

marketing = []
for idx in range(n_marketing_records):
    channel = np.random.choice(channels)
    campaign = np.random.choice(campaigns)
    
    # Use channel-specific conversion rate
    conversion_prob = channel_conversion_rates[channel]
    converted = np.random.choice([True, False], p=[conversion_prob, 1-conversion_prob])
    
    marketing.append({
        'touchpoint_id': f'MKT{str(idx).zfill(7)}',
        'subscriber_id': np.random.choice(subscribers['subscriber_id']),
        'channel': channel,
        'campaign': campaign,
        'touchpoint_date': pd.Timestamp('2022-01-01') + timedelta(days=np.random.randint(0, 730)),
        'converted': converted,
        'cost': channel_costs[channel]
    })

marketing_df = pd.DataFrame(marketing)

print(f"   ✓ Generated {len(marketing_df):,} marketing touchpoints")
print(f"   ✓ Total marketing spend: ${marketing_df['cost'].sum():,.2f}")
print(f"   ✓ Total conversions: {marketing_df['converted'].sum():,}")
print(f"   ✓ Overall conversion rate: {marketing_df['converted'].mean()*100:.1f}%")

# ===========================
# SAVE TO CSV FILES
# ===========================
print("\n" + "=" * 60)
print("Saving data to CSV files...")
print("=" * 60)

subscribers.to_csv('subscribers.csv', index=False)
print("✓ Saved: subscribers.csv")

subscriptions_df.to_csv('subscriptions.csv', index=False)
print("✓ Saved: subscriptions.csv")

viewing_df.to_csv('viewing_activity.csv', index=False)
print("✓ Saved: viewing_activity.csv")

marketing_df.to_csv('marketing_touchpoints.csv', index=False)
print("✓ Saved: marketing_touchpoints.csv")

# ===========================
# DATA SUMMARY
# ===========================
print("\n" + "=" * 60)
print("DATA GENERATION COMPLETE!")
print("=" * 60)
print("\nSummary Statistics:")
print(f"  • Total Subscribers: {len(subscribers):,}")
print(f"  • Total Subscriptions: {len(subscriptions_df):,}")
print(f"  • Total Viewing Records: {len(viewing_df):,}")
print(f"  • Total Marketing Touchpoints: {len(marketing_df):,}")
print(f"\nTotal Records Generated: {len(subscribers) + len(subscriptions_df) + len(viewing_df) + len(marketing_df):,}")

print("\n" + "=" * 60)
print("Files created:")
print("  1. subscribers.csv")
print("  2. subscriptions.csv")
print("  3. viewing_activity.csv")
print("  4. marketing_touchpoints.csv")
print("=" * 60)

# ===========================
# PREVIEW DATA
# ===========================
print("\n" + "=" * 60)
print("DATA PREVIEWS")
print("=" * 60)

print("\n📊 SUBSCRIBERS (first 5 rows):")
print(subscribers.head())

print("\n📊 SUBSCRIPTIONS (first 5 rows):")
print(subscriptions_df.head())

print("\n📊 VIEWING_ACTIVITY (first 5 rows):")
print(viewing_df.head())

print("\n📊 MARKETING_TOUCHPOINTS (first 5 rows):")
print(marketing_df.head())

print("\n" + "=" * 60)
print("✅ All data generated successfully!")
print("=" * 60)