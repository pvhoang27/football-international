import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Cài đặt chung cho biểu đồ
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.sans-serif'] = ['Arial'] # Đảm bảo font chữ hiển thị tốt

# --- Tải Dữ Liệu ---
try:
    results = pd.read_csv('results.csv')
    goalscorers = pd.read_csv('goalscorers.csv')
    shootouts = pd.read_csv('shootouts.csv')
    print("Tải dữ liệu thành công!")
except FileNotFoundError:
    print("LỖI: Không tìm thấy tệp. Vui lòng đảm bảo các tệp .csv (results, goalscorers, shootouts) ở cùng thư mục với tệp mã Python này.")
    exit()

# --- Bắt đầu Phân Tích EDA cho Argentina ---
print("\n--- Bắt đầu phân tích EDA cho đội tuyển Argentina ---")

# 1. Phân tích thành tích tổng thể
argentina_matches = results[(results['home_team'] == 'Argentina') | (results['away_team'] == 'Argentina')].copy()
argentina_matches['date'] = pd.to_datetime(argentina_matches['date'])

# Tính toán thắng, thua, hòa
wins = 0
draws = 0
losses = 0

for _, row in argentina_matches.iterrows():
    is_home = row['home_team'] == 'Argentina'
    if (is_home and row['home_score'] > row['away_score']) or \
       (not is_home and row['away_score'] > row['home_score']):
        wins += 1
    elif row['home_score'] == row['away_score']:
        draws += 1
    else:
        losses += 1

match_outcomes = pd.DataFrame({'Thành tích': ['Thắng', 'Hòa', 'Thua'], 'Số trận': [wins, draws, losses]})

plt.figure(figsize=(8, 8))
plt.pie(match_outcomes['Số trận'], labels=match_outcomes['Thành tích'], autopct='%1.1f%%',
        colors=['#75AADB', '#D3D3D3', '#E45757'], startangle=140)
plt.title('Thành Tích Thi Đấu Tổng Thể Của Argentina', fontsize=16)
plt.savefig('argentina_overall_performance.png')
plt.close()
print("1. Đã tạo biểu đồ 'Thành tích tổng thể của Argentina'.")


# 2. Top Cầu Thủ Ghi Bàn
argentina_goals = goalscorers[goalscorers['team'] == 'Argentina'].copy()
top_10_scorers = argentina_goals['scorer'].value_counts().nlargest(10).sort_values(ascending=True)

plt.figure(figsize=(12, 8))
ax = top_10_scorers.plot(kind='barh', color=sns.color_palette("viridis", 10))
ax.set_title('Top 10 Cầu Thủ Ghi Bàn Nhiều Nhất Lịch Sử Argentina', fontsize=16)
ax.set_xlabel('Số Bàn Thắng')
for i, v in enumerate(top_10_scorers):
    ax.text(v + 0.5, i, str(v), color='black', va='center', fontweight='bold')
plt.tight_layout()
plt.savefig('argentina_top_scorers.png')
plt.close()
print("2. Đã tạo biểu đồ 'Top 10 cầu thủ ghi bàn'.")

# Phân tích riêng về Lionel Messi
if not argentina_goals.empty:
    total_goals = len(argentina_goals)
    messi_goals = argentina_goals[argentina_goals['scorer'] == 'Lionel Messi'].shape[0]
    messi_percentage = (messi_goals / total_goals) * 100
    print(f"\n   -> Phân tích Lionel Messi: Ghi {messi_goals} bàn, chiếm {messi_percentage:.2f}% tổng số bàn thắng của Argentina trong bộ dữ liệu.")


# 3. Thành Tích Sút Luân Lưu
argentina_shootouts = shootouts[(shootouts['home_team'] == 'Argentina') | (shootouts['away_team'] == 'Argentina')]
shootout_wins = argentina_shootouts[argentina_shootouts['winner'] == 'Argentina'].shape[0]
shootout_total = len(argentina_shootouts)
shootout_losses = shootout_total - shootout_wins

shootout_record = pd.DataFrame({'Kết quả': ['Thắng Luân Lưu', 'Thua Luân Lưu'], 'Số lần': [shootout_wins, shootout_losses]})

plt.figure(figsize=(8, 6))
sns.barplot(data=shootout_record, x='Kết quả', y='Số lần', palette=['skyblue', 'salmon'])
plt.title('Thành Tích Sút Luân Lưu Của Argentina', fontsize=16)
plt.ylabel('Số Lần')
plt.xlabel('')
plt.savefig('argentina_shootout_performance.png')
plt.close()
print("3. Đã tạo biểu đồ 'Thành tích sút luân lưu'.")


# 4. Thành Tích Đối Đầu (Head-to-Head)
def get_result(row, team):
    if (row['home_team'] == team and row['home_score'] > row['away_score']) or \
       (row['away_team'] == team and row['away_score'] > row['home_score']):
        return 'Thắng'
    elif row['home_score'] == row['away_score']:
        return 'Hòa'
    else:
        return 'Thua'

argentina_matches['result'] = argentina_matches.apply(get_result, axis=1, team='Argentina')

rivals = ['Brazil', 'Germany', 'Uruguay', 'England', 'Netherlands']
h2h_list = []
for rival in rivals:
    h2h_matches = argentina_matches[(argentina_matches['home_team'] == rival) | (argentina_matches['away_team'] == rival)]
    if not h2h_matches.empty:
        results_count = h2h_matches['result'].value_counts()
        h2h_list.append({
            'Đối thủ': rival,
            'Thắng': results_count.get('Thắng', 0),
            'Hòa': results_count.get('Hòa', 0),
            'Thua': results_count.get('Thua', 0),
            'Tổng số trận': len(h2h_matches)
        })

h2h_df = pd.DataFrame(h2h_list)
print("\n4. Thành tích đối đầu với các đối thủ lớn:")
print(h2h_df.to_string(index=False))


print("\n--- Phân tích EDA cho Argentina hoàn tất! ---")