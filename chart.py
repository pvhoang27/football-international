import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the datasets
results = pd.read_csv('results.csv')
goalscorers = pd.read_csv('goalscorers.csv')
shootouts = pd.read_csv('shootouts.csv')
former_names = pd.read_csv('former_names.csv')

# --- Data Cleaning and Preprocessing ---

# Convert date columns to datetime objects
results['date'] = pd.to_datetime(results['date'])
goalscorers['date'] = pd.to_datetime(goalscorers['date'])
shootouts['date'] = pd.to_datetime(shootouts['date'])
former_names['start_date'] = pd.to_datetime(former_names['start_date'])
former_names['end_date'] = pd.to_datetime(former_names['end_date'])

# Handle missing values in goalscorers dataset
goalscorers['scorer'].fillna('Unknown Scorer', inplace=True)
goalscorers['minute'].fillna(goalscorers['minute'].median(), inplace=True)

# --- Data Transformation and Feature Engineering ---

# Create a mapping from former country names to current names
name_mapping = {}
for index, row in former_names.iterrows():
    name_mapping[row['former']] = row['current']

# Replace former names with current names in results and goalscorers datasets
results.replace(name_mapping, inplace=True)
goalscorers.replace(name_mapping, inplace=True)
shootouts.replace(name_mapping, inplace=True)

# Set plot style
sns.set_style("whitegrid")

# --- Chart 1: Top 10 All-Time Goalscorers ---
top_10_scorers = goalscorers['scorer'].value_counts().nlargest(10)
plt.figure(figsize=(10, 6))
sns.barplot(x=top_10_scorers.values, y=top_10_scorers.index, palette='viridis')
plt.title('Top 10 cầu thủ ghi bàn nhiều nhất mọi thời đại', fontsize=16)
plt.xlabel('Số bàn thắng', fontsize=12)
plt.ylabel('Cầu thủ', fontsize=12)
plt.tight_layout()
plt.savefig('top_10_goalscorers.png')

# --- Chart 2: Top 10 Tournaments by Total Goals ---
merged_data = pd.merge(goalscorers, results, on=['date', 'home_team', 'away_team'], how='left')
goals_per_tournament = merged_data.groupby('tournament')['scorer'].count().nlargest(10)
plt.figure(figsize=(12, 7))
sns.barplot(x=goals_per_tournament.index, y=goals_per_tournament.values, palette='plasma')
plt.title('Top 10 giải đấu có nhiều bàn thắng nhất', fontsize=16)
plt.xlabel('Giải đấu', fontsize=12)
plt.ylabel('Tổng số bàn thắng', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('top_10_tournaments.png')

# --- Chart 3: Top 10 Teams by Shootout Win Percentage ---
shootout_wins = shootouts['winner'].value_counts()
home_shootouts = shootouts['home_team'].value_counts()
away_shootouts = shootouts['away_team'].value_counts()
total_shootouts = home_shootouts.add(away_shootouts, fill_value=0)
# Filter for teams with at least 5 shootouts for a more meaningful percentage
total_shootouts_filtered = total_shootouts[total_shootouts >= 5]
shootout_win_percentage = (shootout_wins / total_shootouts_filtered).dropna().sort_values(ascending=False).nlargest(10)
plt.figure(figsize=(10, 6))
sns.barplot(x=shootout_win_percentage.values, y=shootout_win_percentage.index, palette='magma')
plt.title('Top 10 đội có tỷ lệ thắng penalty cao nhất (tối thiểu 5 lần đá)', fontsize=14)
plt.xlabel('Tỷ lệ thắng', fontsize=12)
plt.ylabel('Đội tuyển', fontsize=12)
plt.xlim(0, 1)
plt.tight_layout()
plt.savefig('shootout_win_percentage.png')

# --- Chart 4: Number of matches per year ---
results['year'] = results['date'].dt.year
matches_per_year = results['year'].value_counts().sort_index()
plt.figure(figsize=(15, 6))
matches_per_year.plot(kind='line', marker='o', linestyle='-')
plt.title('Số trận đấu quốc tế theo năm', fontsize=16)
plt.xlabel('Năm', fontsize=12)
plt.ylabel('Số trận đấu', fontsize=12)
plt.grid(True)
plt.tight_layout()
plt.savefig('matches_per_year.png')

# --- Chart 5: Heatmap of most frequent head-to-head matches ---
# Get the top 15 teams with the most matches
top_teams = results['home_team'].value_counts().nlargest(15).index
filtered_results = results[(results['home_team'].isin(top_teams)) & (results['away_team'].isin(top_teams))]

# Create a pivot table for the heatmap
match_counts = filtered_results.groupby(['home_team', 'away_team']).size().unstack(fill_value=0)
plt.figure(figsize=(12, 10))
sns.heatmap(match_counts, cmap="YlGnBu", annot=True, fmt="d")
plt.title('Bản đồ nhiệt các cặp đối đầu thường xuyên nhất (Top 15 đội)', fontsize=14)
plt.xlabel('Đội khách', fontsize=12)
plt.ylabel('Đội nhà', fontsize=12)
plt.tight_layout()
plt.savefig('match_heatmap.png')