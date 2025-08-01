import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Tải dữ liệu từ các tệp CSV
try:
    results = pd.read_csv('results.csv')
    goalscorers = pd.read_csv('goalscorers.csv')
    shootouts = pd.read_csv('shootouts.csv')
except FileNotFoundError as e:
    print(f"Lỗi: Không thể tìm thấy tệp. Vui lòng đảm bảo các tệp .csv ở cùng thư mục với tệp mã python.")
    print(e)
    exit()

# Cài đặt phong cách cho biểu đồ
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 7)
plt.rcParams['font.sans-serif'] = ['Arial'] # Sử dụng font chữ hỗ trợ tiếng Việt nếu cần

# --- Phân tích dữ liệu khám phá (EDA) cho Bồ Đào Nha ---

print("--- Bắt đầu phân tích EDA cho đội tuyển Bồ Đào Nha ---")

# 1. Phân tích thành tích tổng thể
portugal_matches = results[(results['home_team'] == 'Portugal') | (results['away_team'] == 'Portugal')].copy()
portugal_matches['date'] = pd.to_datetime(portugal_matches['date'])

wins = 0
losses = 0
draws = 0

for index, row in portugal_matches.iterrows():
    if (row['home_team'] == 'Portugal' and row['home_score'] > row['away_score']) or \
       (row['away_team'] == 'Portugal' and row['away_score'] > row['home_score']):
        wins += 1
    elif row['home_score'] == row['away_score']:
        draws += 1
    else:
        losses += 1

match_outcomes = pd.DataFrame({
    'Outcome': ['Thắng', 'Hòa', 'Thua'],
    'Count': [wins, draws, losses]
})

plt.figure(figsize=(8, 8))
plt.pie(match_outcomes['Count'], labels=match_outcomes['Outcome'], autopct='%1.1f%%', startangle=90, colors=['#4CAF50', '#FFC107', '#F44336'])
plt.title('Thành Tích Thi Đấu Tổng Thể Của Bồ Đào Nha', fontsize=16)
plt.savefig('portugal_overall_performance.png')
plt.close()
print("Đã tạo biểu đồ 'Thành tích tổng thể'.")

# 2. Thành tích theo giải đấu
def get_portugal_result(row):
    if (row['home_team'] == 'Portugal' and row['home_score'] > row['away_score']) or \
       (row['away_team'] == 'Portugal' and row['away_score'] > row['home_score']):
        return 'Thắng'
    elif row['home_score'] == row['away_score']:
        return 'Hòa'
    else:
        return 'Thua'

portugal_matches['result'] = portugal_matches.apply(get_portugal_result, axis=1)
tournament_performance = portugal_matches.groupby('tournament')['result'].value_counts().unstack().fillna(0)
# Lọc các giải đấu quan trọng và giao hữu để biểu đồ dễ đọc hơn
major_tournaments_list = [
    'FIFA World Cup', 'UEFA European Championship', 'UEFA Nations League', 
    'FIFA Confederations Cup', 'Friendly'
]
# Lấy các giải đấu có trong dữ liệu
existing_tournaments = [t for t in major_tournaments_list if t in tournament_performance.index]
major_tournaments = tournament_performance.loc[existing_tournaments]

major_tournaments.plot(kind='bar', stacked=True, colormap='viridis', figsize=(14, 8))
plt.title('Thành Tích Của Bồ Đào Nha Tại Các Giải Đấu Lớn', fontsize=16)
plt.xlabel('Giải đấu', fontsize=12)
plt.ylabel('Số trận', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.legend(title='Kết quả')
plt.tight_layout()
plt.savefig('portugal_tournament_performance.png')
plt.close()
print("Đã tạo biểu đồ 'Thành tích theo giải đấu'.")

# 3. Top cầu thủ ghi bàn cho Bồ Đào Nha
portugal_goals = goalscorers[goalscorers['team'] == 'Portugal']
top_10_scorers = portugal_goals['scorer'].value_counts().nlargest(10).sort_values(ascending=True)

plt.figure(figsize=(12, 8))
ax = top_10_scorers.plot(kind='barh', color=sns.color_palette('plasma', 10))
plt.title('Top 10 Cầu Thủ Ghi Bàn Nhiều Nhất Cho Bồ Đào Nha', fontsize=16)
plt.xlabel('Số bàn thắng', fontsize=12)
plt.ylabel('Cầu thủ', fontsize=12)
for p in ax.patches:
    ax.annotate(str(int(p.get_width())), (p.get_width() + 0.3, p.get_y() + p.get_height() / 2), va='center')
plt.tight_layout()
plt.savefig('portugal_top_scorers.png')
plt.close()
print("Đã tạo biểu đồ 'Top 10 cầu thủ ghi bàn'.")


# 4. Phân tích đóng góp của Cristiano Ronaldo
if not portugal_goals.empty:
    total_portugal_goals = portugal_goals.shape[0]
    ronaldo_goals = portugal_goals[portugal_goals['scorer'] == 'Cristiano Ronaldo'].shape[0]
    if total_portugal_goals > 0:
        ronaldo_percentage = (ronaldo_goals / total_portugal_goals) * 100
        print("\n--- Phân Tích Về Cristiano Ronaldo ---")
        print(f"Tổng số bàn thắng của Bồ Đào Nha trong bộ dữ liệu: {total_portugal_goals}")
        print(f"Số bàn thắng của Cristiano Ronaldo: {ronaldo_goals}")
        print(f"Tỷ lệ đóng góp của Cristiano Ronaldo: {ronaldo_percentage:.2f}%")

# 5. Thành tích sút luân lưu
portugal_shootouts = shootouts[(shootouts['home_team'] == 'Portugal') | (shootouts['away_team'] == 'Portugal')]
shootout_wins = portugal_shootouts[portugal_shootouts['winner'] == 'Portugal'].shape[0]
shootout_total = portugal_shootouts.shape[0]
shootout_losses = shootout_total - shootout_wins

shootout_record = pd.DataFrame({
    'Outcome': ['Thắng Luân Lưu', 'Thua Luân Lưu'],
    'Count': [shootout_wins, shootout_losses]
})

plt.figure(figsize=(8, 6))
sns.barplot(x='Outcome', y='Count', data=shootout_record, palette=['#28a745', '#dc3545'])
plt.title('Thành Tích Sút Luân Lưu Của Bồ Đào Nha', fontsize=16)
plt.xlabel('Kết quả', fontsize=12)
plt.ylabel('Số lần', fontsize=12)
plt.savefig('portugal_shootout_performance.png')
plt.close()
print("Đã tạo biểu đồ 'Thành tích sút luân lưu'.")


# 6. Thành tích đối đầu với các đối thủ lớn
rivals = ['Spain', 'France', 'Brazil', 'Argentina', 'Germany', 'England']
h2h_summary = []

for rival in rivals:
    h2h_matches = portugal_matches[
        (portugal_matches['home_team'] == rival) | (portugal_matches['away_team'] == rival)
    ]
    
    if not h2h_matches.empty:
        wins_h2h = h2h_matches[h2h_matches['result'] == 'Thắng'].shape[0]
        draws_h2h = h2h_matches[h2h_matches['result'] == 'Hòa'].shape[0]
        losses_h2h = h2h_matches[h2h_matches['result'] == 'Thua'].shape[0]
        
        h2h_summary.append({
            'Đối thủ': rival,
            'Thắng': wins_h2h,
            'Hòa': draws_h2h,
            'Thua': losses_h2h,
            'Tổng số trận': len(h2h_matches)
        })

if h2h_summary:
    h2h_df = pd.DataFrame(h2h_summary)
    print("\n--- Thành Tích Đối Đầu Với Các Đối Thủ Lớn ---")
    print(h2h_df.to_string(index=False))

print("\n--- Phân tích EDA cho Bồ Đào Nha hoàn tất! ---")