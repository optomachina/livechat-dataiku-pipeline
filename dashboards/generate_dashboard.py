#!/usr/bin/env python3
"""
LiveChat Manager Dashboard Generator
Creates static visualizations from the CSV data for management review.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style for professional plots
plt.style.use('default')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

def load_and_process_data():
    """Load and preprocess the CSV data"""
    print("Loading data...")
    df = pd.read_csv('three_days_sample.csv')
    
    # Data preprocessing
    df['thread_created_at'] = pd.to_datetime(df['thread_created_at'])
    df['last_message_timestamp'] = pd.to_datetime(df['last_message_timestamp'])
    
    # Extract date and hour for analysis
    df['date'] = df['thread_created_at'].dt.date
    df['hour'] = df['thread_created_at'].dt.hour
    df['day_name'] = df['thread_created_at'].dt.day_name()
    
    # Calculate response time (time between thread creation and last message)
    df['response_time_minutes'] = (df['last_message_timestamp'] - df['thread_created_at']).dt.total_seconds() / 60
    
    # Clean agent names
    df['agent_display_name'] = df['agent_name'].fillna('Unassigned')
    
    print(f"Loaded {len(df)} records from {df['date'].min()} to {df['date'].max()}")
    return df

def create_kpi_summary(df):
    """Generate key performance indicators"""
    print("Calculating KPIs...")
    
    total_chats = len(df)
    unique_customers = df['customer_id'].nunique()
    unique_agents = df[df['agent_display_name'] != 'Unassigned']['agent_display_name'].nunique()
    avg_response_time = df['response_time_minutes'].median()
    active_chats = df['thread_active'].sum()
    resolution_rate = ((total_chats - active_chats) / total_chats * 100)
    
    # Create KPI visualization
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    fig.suptitle('LiveChat Key Performance Indicators', fontsize=16, fontweight='bold')
    
    kpis = [
        ('Total Conversations', total_chats, 'lightblue'),
        ('Unique Customers', unique_customers, 'lightgreen'),
        ('Active Agents', unique_agents, 'lightcoral'),
        ('Avg Response Time (min)', f"{avg_response_time:.1f}", 'gold'),
        ('Active Conversations', active_chats, 'orange'),
        ('Resolution Rate (%)', f"{resolution_rate:.1f}", 'mediumpurple')
    ]
    
    for i, (title, value, color) in enumerate(kpis):
        row, col = divmod(i, 3)
        ax = axes[row, col]
        ax.bar([title], [1], color=color, alpha=0.7)
        ax.text(0, 0.5, str(value), ha='center', va='center', fontsize=24, fontweight='bold')
        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('kpi_dashboard.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("✓ KPI dashboard saved as kpi_dashboard.png")

def create_agent_performance(df):
    """Analyze agent performance"""
    print("Analyzing agent performance...")
    
    agent_stats = df[df['agent_display_name'] != 'Unassigned'].groupby('agent_display_name').agg({
        'chat_id': 'count',
        'response_time_minutes': 'median',
        'thread_active': lambda x: (x == False).sum(),
        'customer_id': 'nunique'
    }).round(2)
    
    agent_stats.columns = ['Total_Chats', 'Median_Response_Time', 'Resolved_Chats', 'Unique_Customers']
    agent_stats['Resolution_Rate'] = (agent_stats['Resolved_Chats'] / agent_stats['Total_Chats'] * 100).round(1)
    agent_stats = agent_stats.sort_values('Total_Chats', ascending=False)
    
    # Top 10 agents
    top_agents = agent_stats.head(10)
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Agent Performance Dashboard', fontsize=16, fontweight='bold')
    
    # Chat volume
    top_agents['Total_Chats'].plot(kind='bar', ax=ax1, color='skyblue')
    ax1.set_title('Chat Volume by Agent')
    ax1.set_ylabel('Number of Chats')
    ax1.tick_params(axis='x', rotation=45)
    
    # Response time
    top_agents['Median_Response_Time'].plot(kind='bar', ax=ax2, color='lightcoral')
    ax2.set_title('Median Response Time by Agent')
    ax2.set_ylabel('Minutes')
    ax2.tick_params(axis='x', rotation=45)
    
    # Resolution rate
    top_agents['Resolution_Rate'].plot(kind='bar', ax=ax3, color='lightgreen')
    ax3.set_title('Resolution Rate by Agent')
    ax3.set_ylabel('Percentage (%)')
    ax3.tick_params(axis='x', rotation=45)
    
    # Customers served
    top_agents['Unique_Customers'].plot(kind='bar', ax=ax4, color='gold')
    ax4.set_title('Unique Customers Served')
    ax4.set_ylabel('Number of Customers')
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('agent_performance.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("✓ Agent performance dashboard saved as agent_performance.png")

def create_time_analysis(df):
    """Analyze time patterns"""
    print("Analyzing time patterns...")
    
    daily_volume = df.groupby('date').size()
    hourly_volume = df.groupby('hour').size()
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Customer Volume and Time Analysis', fontsize=16, fontweight='bold')
    
    # Daily volume
    daily_volume.plot(kind='line', marker='o', ax=ax1, color='blue', linewidth=2, markersize=6)
    ax1.set_title('Daily Chat Volume Trend')
    ax1.set_ylabel('Number of Chats')
    ax1.grid(True, alpha=0.3)
    
    # Hourly distribution
    hourly_volume.plot(kind='bar', ax=ax2, color='orange', alpha=0.7)
    ax2.set_title('Hourly Chat Distribution')
    ax2.set_ylabel('Number of Chats')
    ax2.set_xlabel('Hour of Day')
    
    # Response time distribution
    response_times = df['response_time_minutes'][df['response_time_minutes'] < 120]  # Cap at 2 hours
    ax3.hist(response_times, bins=30, color='green', alpha=0.7, edgecolor='black')
    ax3.set_title('Response Time Distribution')
    ax3.set_xlabel('Response Time (minutes)')
    ax3.set_ylabel('Frequency')
    
    # Day of week analysis
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    daily_avg = df.groupby('day_name').size().reindex(day_order)
    daily_avg.plot(kind='bar', ax=ax4, color='purple', alpha=0.7)
    ax4.set_title('Average Chats by Day of Week')
    ax4.set_ylabel('Number of Chats')
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('time_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("✓ Time analysis dashboard saved as time_analysis.png")

def create_geographic_analysis(df):
    """Analyze geographic distribution"""
    print("Analyzing geographic distribution...")
    
    country_stats = df.groupby('customer_country').agg({
        'chat_id': 'count',
        'customer_id': 'nunique'
    })
    country_stats.columns = ['Total_Chats', 'Unique_Customers']
    country_stats = country_stats.sort_values('Total_Chats', ascending=False)
    
    # Top cities
    city_stats = df.groupby(['customer_country', 'customer_city']).size().reset_index(name='chat_count')
    city_stats = city_stats.sort_values('chat_count', ascending=False).head(15)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle('Geographic Distribution Analysis', fontsize=16, fontweight='bold')
    
    # Top countries
    top_countries = country_stats.head(10)
    top_countries['Total_Chats'].plot(kind='bar', ax=ax1, color='skyblue', alpha=0.7)
    ax1.set_title('Top Countries by Chat Volume')
    ax1.set_ylabel('Number of Chats')
    ax1.tick_params(axis='x', rotation=45)
    
    # Top cities
    city_labels = [f"{row['customer_city']}" for _, row in city_stats.head(10).iterrows()]
    ax2.bar(range(len(city_labels)), city_stats.head(10)['chat_count'], color='lightcoral', alpha=0.7)
    ax2.set_title('Top Cities by Chat Volume')
    ax2.set_ylabel('Number of Chats')
    ax2.set_xticks(range(len(city_labels)))
    ax2.set_xticklabels(city_labels, rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig('geographic_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("✓ Geographic analysis saved as geographic_analysis.png")

def create_insights_summary(df):
    """Generate key insights summary"""
    print("Generating insights...")
    
    # Calculate key metrics
    total_chats = len(df)
    unique_customers = df['customer_id'].nunique()
    unique_agents = df[df['agent_display_name'] != 'Unassigned']['agent_display_name'].nunique()
    avg_response_time = df['response_time_minutes'].median()
    active_chats = df['thread_active'].sum()
    resolution_rate = ((total_chats - active_chats) / total_chats * 100)
    
    # Peak analysis
    hourly_volume = df.groupby('hour').size()
    peak_hour = hourly_volume.idxmax()
    peak_volume = hourly_volume.max()
    
    # Top performing agent
    agent_stats = df[df['agent_display_name'] != 'Unassigned'].groupby('agent_display_name').agg({
        'chat_id': 'count'
    })
    top_agent = agent_stats['chat_id'].idxmax()
    top_agent_chats = agent_stats.loc[top_agent, 'chat_id']
    
    # Top country
    country_stats = df.groupby('customer_country').size()
    top_country = country_stats.idxmax()
    top_country_chats = country_stats.max()
    
    # Response time performance
    fast_responses = (df['response_time_minutes'] <= 5).sum()
    fast_response_rate = fast_responses / total_chats * 100
    
    insights_text = f"""
KEY INSIGHTS FOR MANAGEMENT
═══════════════════════════════════════════════

📊 OPERATIONAL METRICS
• Total conversations: {total_chats:,}
• Unique customers served: {unique_customers:,}
• Active agents: {unique_agents}
• Overall resolution rate: {resolution_rate:.1f}%
• Median response time: {avg_response_time:.1f} minutes

🏆 TOP PERFORMERS
• Best agent: {top_agent} ({top_agent_chats} chats)
• Peak support hour: {peak_hour}:00 ({peak_volume} chats)
• Primary market: {top_country} ({top_country_chats} chats, {top_country_chats/total_chats*100:.1f}%)

⚡ PERFORMANCE HIGHLIGHTS  
• Quick response rate: {fast_response_rate:.1f}% responded within 5 minutes
• Agent utilization: {df['agent_present'].sum() / total_chats * 100:.1f}% agent presence
• Active conversations: {active_chats} ({active_chats/total_chats*100:.1f}%)

📈 RECOMMENDATIONS
1. Consider increasing staffing during peak hours ({peak_hour-1}:00-{peak_hour+1}:00)
2. Focus on improving response times - current median is {avg_response_time:.1f} minutes
3. Evaluate timezone coverage for international customers, especially {top_country}
4. Implement automated responses for common queries to improve initial response times
5. Recognize top performers like {top_agent} and identify best practices to share
6. Monitor resolution rate closely - currently at {resolution_rate:.1f}%

Generated on: {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}
Data period: {df['date'].min()} to {df['date'].max()}
"""
    
    # Save insights to text file
    with open('manager_insights.txt', 'w') as f:
        f.write(insights_text)
    
    print("✓ Key insights saved as manager_insights.txt")
    print(insights_text)

def main():
    """Main function to generate all dashboards"""
    print("🚀 LiveChat Manager Dashboard Generator")
    print("=" * 50)
    
    # Load data
    df = load_and_process_data()
    
    # Generate all visualizations
    create_kpi_summary(df)
    create_agent_performance(df)
    create_time_analysis(df)
    create_geographic_analysis(df)
    create_insights_summary(df)
    
    print("\n" + "=" * 50)
    print("✅ Dashboard generation complete!")
    print("Generated files:")
    print("• kpi_dashboard.png - Executive KPI summary")
    print("• agent_performance.png - Agent performance metrics")
    print("• time_analysis.png - Volume and time patterns")
    print("• geographic_analysis.png - Customer geographic distribution")
    print("• manager_insights.txt - Key insights and recommendations")
    print("\nThese files are ready to share with your manager!")

if __name__ == "__main__":
    main()