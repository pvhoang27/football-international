import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the datasets
results = pd.read_csv('results.csv')
goalscorers = pd.read_csv('goalscorers.csv')
shootouts = pd.read_csv('shootouts.csv')

# --- Data Preprocessing for Vietnam Team ---

# Define all names for Vietnam's team history
vietnam_names = ['Vietnam', 'South Vietnam', 'North Vietnam', 'Vietnam Republic']

# Replace all historical names with 'Vietnam' for consistent analysis
results.replace(vietnam_names, 'Vietnam', inplace=True)
goalscorers.replace(vietnam_names, 'Vietnam', inplace=True)
shootouts.replace(vietnam_names, 'Vietnam', inplace=True)

# Convert date columns to datetime objects
results['date'] = pd.to_datetime(results['date'])

# Filter data specifically for Vietnam
vietnam_results = results[(results['home_team'] == 'Vietnam') | (results['away_team'] == 'Vietnam')].copy()
vietnam_goalscorers = goalscorers[goalscorers['team'] == 'Vietnam'].copy()
vietnam_shootouts = shootouts[(shootouts['home_team'] == 'Vietnam') | (shootouts['away_team'] == 'Vietnam')].copy()

# Set plot style
sns.set_style("whitegrid")
plt.rcParams['font.family'] = 'sans-serif' # Use a font that supports Vietnamese characters if available and needed

# --- 1. Overall Statistics & Win/Draw/Loss Pie Chart ---
wins = 0
draws = 0
losses = 0

for index, row in vietnam_results.iterrows():
    if row['home_team'] == 'Vietnam':
        if row['home_score'] > row['away_score']:
            wins += 1
        elif row['home_score'] == row['away_score']:
            draws += 1
        else:
            losses += 1
    else: # Away team
        if row['away_score'] > row['home_score']:
            wins += 1
        elif row['away_score'] == row['home_score']:
            draws += 1
        else:
            losses += 1

total_matches = len(vietnam_results)
record = pd.Series([wins, draws, losses], index=['Thắng', 'Hòa', 'Thua'])

print("--- Thống kê toàn diện của Đội tuyển Việt Nam ---")
print(f"Tổng số trận đã đấu: {total_matches}")
print(f"Thắng: {wins} ({wins/total_matches:.2%})")
print(f"Hòa: {draws} ({draws/total_matches:.2%})")
print(f"Thua: {losses} ({losses/total_matches:.2%})")

# Create Pie Chart
plt.figure(figsize=(8, 8))
plt.pie(record, labels=record.index, autopct='%1.1f%%', startangle=140, colors=['#4CAF50', '#FFC107', '#F44336'])
plt.title('Tỷ lệ Thắng/Hòa/Thua của Đội tuyển Việt Nam', fontsize=16)
plt.ylabel('') # Hide the y-label
plt.savefig('vietnam_record_pie.png')

# --- 2. Top 10 Goalscorers ---
top_10_vietnam_scorers = vietnam_goalscorers['scorer'].value_counts().nlargest(10)

print("\n--- Top 10 cầu thủ ghi bàn hàng đầu ---")
print(top_10_vietnam_scorers)

# Create Bar Chart
plt.figure(figsize=(10, 7))
sns.barplot(x=top_10_vietnam_scorers.values, y=top_10_vietnam_scorers.index, palette='crest')
plt.title('Top 10 cầu thủ ghi bàn hàng đầu của Việt Nam', fontsize=16)
plt.xlabel('Số bàn thắng', fontsize=12)
plt.ylabel('Cầu thủ', fontsize=12)
plt.tight_layout()
plt.savefig('vietnam_top_scorers.png')

# --- 3. Most Frequent Opponents ---
def get_opponent(row):
    return row['away_team'] if row['home_team'] == 'Vietnam' else row['home_team']

vietnam_results['opponent'] = vietnam_results.apply(get_opponent, axis=1)
top_10_opponents = vietnam_results['opponent'].value_counts().nlargest(10)

print("\n--- Top 10 đối thủ thường gặp nhất ---")
print(top_10_opponents)

# Create Bar Chart
plt.figure(figsize=(10, 7))
sns.barplot(x=top_10_opponents.values, y=top_10_opponents.index, palette='flare')
plt.title('Top 10 đối thủ Việt Nam gặp nhiều nhất', fontsize=16)
plt.xlabel('Số trận', fontsize=12)
plt.ylabel('Đối thủ', fontsize=12)
plt.tight_layout()
plt.savefig('vietnam_opponents.png')


# --- 4. Performance Over Time ---
def get_result(row):
    if (row['home_team'] == 'Vietnam' and row['home_score'] > row['away_score']) or \
       (row['away_team'] == 'Vietnam' and row['away_score'] > row['home_score']):
        return 'Thắng'
    elif row['home_score'] == row['away_score']:
        return 'Hòa'
    else:
        return 'Thua'

vietnam_results['year'] = vietnam_results['date'].dt.year
vietnam_results['result'] = vietnam_results.apply(get_result, axis=1)
performance_over_time = vietnam_results.groupby(['year', 'result']).size().unstack(fill_value=0)

# Create Stacked Bar Chart
performance_over_time.plot(kind='bar', stacked=True, figsize=(18, 8), color=['#4CAF50', '#FFC107', '#F44336'])
plt.title('Thành tích của Đội tuyển Việt Nam qua các năm', fontsize=16)
plt.xlabel('Năm', fontsize=12)
plt.ylabel('Số trận', fontsize=12)
plt.legend(title='Kết quả')
plt.tight_layout()
plt.savefig('vietnam_performance_over_time.png')

# --- 5. Shootout Statistics ---
shootout_total = len(vietnam_shootouts)
shootout_wins = len(vietnam_shootouts[vietnam_shootouts['winner'] == 'Vietnam'])
shootout_win_rate = shootout_wins / shootout_total if shootout_total > 0 else 0

print("\n--- Thống kê sút luân lưu ---")
print(f"Tổng số lần sút luân lưu: {shootout_total}")
print(f"Số lần thắng: {shootout_wins}")
print(f"Tỷ lệ thắng: {shootout_win_rate:.2%}")