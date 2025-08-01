import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Tải dữ liệu từ các tệp CSV
try:
    goalscorers = pd.read_csv('goalscorers.csv')
    results = pd.read_csv('results.csv')
    shootouts = pd.read_csv('shootouts.csv')
except FileNotFoundError as e:
    print(f"Lỗi: không tìm thấy tệp. Vui lòng đảm bảo các tệp .csv nằm trong cùng thư mục với mã nguồn.")
    print(e)
    exit()

# Thiết lập phong cách cho biểu đồ
sns.set_style("whitegrid")

# --- Phân tích cầu thủ: Ronaldo vs Messi ---

# Lọc dữ liệu cho Messi và Ronaldo
players = ['Cristiano Ronaldo', 'Lionel Messi']
player_goals = goalscorers[goalscorers['scorer'].isin(players)].copy()

# Chuyển đổi cột 'date' sang định dạng datetime
player_goals['date'] = pd.to_datetime(player_goals['date'])
player_goals['year'] = player_goals['date'].dt.year

# 1. So sánh tổng số bàn thắng
plt.figure(figsize=(8, 6))
total_goals = player_goals.groupby('scorer').size().sort_values(ascending=False)
ax = sns.barplot(x=total_goals.index, y=total_goals.values, palette='viridis')
plt.title('Tổng số bàn thắng: Cristiano Ronaldo vs. Lionel Messi', fontsize=16)
plt.xlabel('Cầu thủ', fontsize=12)
plt.ylabel('Tổng số bàn thắng', fontsize=12)
for p in ax.patches:
    ax.annotate(f'{int(p.get_height())}', (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center', va='center', xytext=(0, 9), textcoords='offset points')
plt.savefig('ronaldo_messi_total_goals.png')
plt.close()


# 2. Xu hướng ghi bàn theo năm
goals_per_year = player_goals.groupby(['year', 'scorer']).size().unstack(fill_value=0)
goals_per_year.plot(kind='line', marker='o', figsize=(14, 7))
plt.title('Số bàn thắng mỗi năm: Cristiano Ronaldo vs. Lionel Messi', fontsize=16)
plt.xlabel('Năm', fontsize=12)
plt.ylabel('Số bàn thắng', fontsize=12)
plt.legend(title='Cầu thủ')
plt.grid(True)
plt.savefig('ronaldo_messi_goals_per_year.png')
plt.close()


# 3. Loại bàn thắng (Phạt đền vs. Không phải phạt đền)
goal_types = player_goals.groupby(['scorer', 'penalty']).size().unstack(fill_value=0)
goal_types.rename(columns={False: 'Không phải phạt đền', True: 'Phạt đền'}, inplace=True)
goal_types.plot(kind='bar', stacked=True, figsize=(10, 7), colormap='coolwarm')
plt.title('Phân loại bàn thắng: Cristiano Ronaldo vs. Lionel Messi', fontsize=16)
plt.xlabel('Cầu thủ', fontsize=12)
plt.ylabel('Số bàn thắng', fontsize=12)
plt.xticks(rotation=0)
plt.legend(title='Loại bàn thắng')
plt.savefig('ronaldo_messi_goal_types.png')
plt.close()


# --- Phân tích quốc gia ---
countries = ['Brazil', 'Portugal', 'Argentina', 'England', 'France', 'Germany']

# Tính toán thắng, thua, hòa
def get_result(row, team):
    if (row['home_team'] == team and row['home_score'] > row['away_score']) or \
       (row['away_team'] == team and row['away_score'] > row['home_score']):
        return 'win'
    elif row['home_score'] == row['away_score']:
        return 'draw'
    else:
        return 'loss'

summary_list = []
for country in countries:
    wins = 0
    losses = 0
    draws = 0
    goals_for = 0
    goals_against = 0

    country_matches = results[(results['home_team'] == country) | (results['away_team'] == country)]
    
    for index, row in country_matches.iterrows():
        result = get_result(row, country)
        if result == 'win':
            wins += 1
        elif result == 'loss':
            losses += 1
        else:
            draws += 1
        
        if row['home_team'] == country:
            goals_for += row['home_score']
            goals_against += row['away_score']
        else:
            goals_for += row['away_score']
            goals_against += row['home_score']
            
    summary_list.append({
        'country': country, 'wins': wins, 'losses': losses, 'draws': draws,
        'goals_for': goals_for, 'goals_against': goals_against
    })

summary_df = pd.DataFrame(summary_list)
summary_df_sorted_wins = summary_df.sort_values('wins', ascending=False)

# 4. So sánh Thắng, Thua, Hòa
summary_df_sorted_wins.plot(x='country', y=['wins', 'draws', 'losses'], kind='bar', figsize=(14, 8), colormap='Set2', stacked=True)
plt.title('Kết quả trận đấu của các quốc gia được chọn', fontsize=16)
plt.xlabel('Quốc gia', fontsize=12)
plt.ylabel('Số trận đấu', fontsize=12)
plt.xticks(rotation=45)
plt.legend(title='Kết quả')
plt.savefig('country_match_outcomes.png')
plt.close()

# 5. So sánh Bàn thắng và Bàn thua
summary_df_sorted_goals = summary_df.sort_values('goals_for', ascending=False)
summary_df_sorted_goals.plot(x='country', y=['goals_for', 'goals_against'], kind='bar', figsize=(14, 8), colormap='Paired')
plt.title('Bàn thắng và Bàn thua của các quốc gia được chọn', fontsize=16)
plt.xlabel('Quốc gia', fontsize=12)
plt.ylabel('Số bàn thắng', fontsize=12)
plt.xticks(rotation=45)
plt.legend(title='Loại bàn thắng')
plt.savefig('country_goals_comparison.png')
plt.close()

# --- Phân tích loạt sút luân lưu ---
shootout_countries = shootouts[
    shootouts['home_team'].isin(countries) | shootouts['away_team'].isin(countries)
]

shootout_wins = shootout_countries['winner'].value_counts().reset_index()
shootout_wins.columns = ['country', 'shootout_wins']
shootout_wins = shootout_wins[shootout_wins['country'].isin(countries)]

shootout_participation = pd.concat([shootout_countries['home_team'], shootout_countries['away_team']]).value_counts().reset_index()
shootout_participation.columns = ['country', 'total_shootouts']
shootout_participation = shootout_participation[shootout_participation['country'].isin(countries)]

shootout_summary = pd.merge(shootout_participation, shootout_wins, on='country', how='left').fillna(0)
shootout_summary['shootout_losses'] = shootout_summary['total_shootouts'] - shootout_summary['shootout_wins']
shootout_summary.sort_values('shootout_wins', ascending=False, inplace=True)


# 6. Thắng và Thua trong loạt sút luân lưu
plt.figure(figsize=(12, 7))
shootout_summary_melted = shootout_summary.melt(id_vars='country', value_vars=['shootout_wins', 'shootout_losses'],
                                                var_name='outcome', value_name='count')
shootout_summary_melted = shootout_summary_melted.sort_values(by=['country', 'outcome'], ascending=[True, False])

sns.barplot(data=shootout_summary_melted, x='country', y='count', hue='outcome', palette={'shootout_wins': 'gold', 'shootout_losses': 'lightgrey'}, dodge=False)
plt.title('Thành tích sút luân lưu của các quốc gia được chọn', fontsize=16)
plt.xlabel('Quốc gia', fontsize=12)
plt.ylabel('Số lần sút luân lưu', fontsize=12)
plt.legend(title='Kết quả luân lưu')
plt.xticks(rotation=45)
plt.savefig('country_shootout_records.png')
plt.close()


print("Phân tích EDA hoàn tất. Các biểu đồ sau đã được tạo:")
print("1. ronaldo_messi_total_goals.png")
print("2. ronaldo_messi_goals_per_year.png")
print("3. ronaldo_messi_goal_types.png")
print("4. country_match_outcomes.png")
print("5. country_goals_comparison.png")
print("6. country_shootout_records.png")