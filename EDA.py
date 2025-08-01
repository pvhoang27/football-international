import pandas as pd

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

# --- Analysis Examples ---

# 1. Top 10 All-Time Goalscorers
top_10_scorers = goalscorers['scorer'].value_counts().nlargest(10)
print("--- Top 10 All-Time Goalscorers ---")
print(top_10_scorers)

# 2. Total Goals per Tournament
# First, merge results and goalscorers to link goals to tournaments
merged_data = pd.merge(goalscorers, results, on=['date', 'home_team', 'away_team'], how='left')
goals_per_tournament = merged_data.groupby('tournament')['scorer'].count().nlargest(10)
print("\n--- Top 10 Tournaments by Total Goals ---")
print(goals_per_tournament)

# 3. Penalty Shootout Win Percentage
shootout_wins = shootouts['winner'].value_counts()
home_shootouts = shootouts['home_team'].value_counts()
away_shootouts = shootouts['away_team'].value_counts()
total_shootouts = home_shootouts.add(away_shootouts, fill_value=0)
shootout_win_percentage = (shootout_wins / total_shootouts).sort_values(ascending=False).nlargest(10)
print("\n--- Top 10 Teams by Shootout Win Percentage (min. 1 shootout) ---")
print(shootout_win_percentage)

# 4. Most frequent head-to-head matches
match_counts = results.groupby(['home_team', 'away_team']).size().nlargest(10)
print("\n--- Top 10 Most Frequent Head-to-Head Matches ---")
print(match_counts)