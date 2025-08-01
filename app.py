import streamlit as st
import pandas as pd

# Load datasets
shootouts = pd.read_csv("shootouts.csv")
former_names = pd.read_csv("former_names.csv")
goalscorers = pd.read_csv("goalscorers.csv")
results = pd.read_csv("results.csv")

st.set_page_config(layout="wide")
st.title("⚽ Ứng dụng tra cứu Cầu thủ & Quốc gia Ghi bàn")

# Sidebar lựa chọn mode
mode = st.sidebar.selectbox("Chọn chế độ tra cứu", ["Cầu thủ", "Quốc gia"])

def normalize(text):
    return text.strip().lower()

# ============ TRA CỨU CẦU THỦ ============
if mode == "Cầu thủ":
    player_name = st.sidebar.text_input("Nhập tên cầu thủ (ví dụ: Messi)")

    if player_name:
        norm_name = normalize(player_name)
        filtered_goals = goalscorers[goalscorers['scorer'].str.lower() == norm_name]

        if filtered_goals.empty:
            st.warning("❌ Không tìm thấy cầu thủ.")
        else:
            total_goals = len(filtered_goals)
            penalties = filtered_goals['penalty'].sum()
            own_goals = filtered_goals['own_goal'].sum()

            st.subheader(f"📊 Thống kê cho: {player_name}")
            st.markdown(f"- Tổng số bàn: **{total_goals}**")
            st.markdown(f"- Bàn penalty: **{penalties}**")
            st.markdown(f"- Phản lưới nhà: **{own_goals}**")

            filtered_goals['year'] = pd.to_datetime(filtered_goals['date']).dt.year
            goals_per_year = filtered_goals.groupby('year').size().reset_index(name='goals')
            st.bar_chart(goals_per_year.set_index('year'))

            st.subheader("📄 Danh sách trận ghi bàn")
            merged = pd.merge(filtered_goals, results, on=['date', 'home_team', 'away_team'], how='left')
            st.dataframe(merged[['date', 'home_team', 'away_team', 'minute', 'tournament', 'country']])

            st.subheader("🎯 Trận liên quan loạt luân lưu")
            shootout_related = shootouts[
                (shootouts['home_team'].isin(filtered_goals['team'])) |
                (shootouts['away_team'].isin(filtered_goals['team']))
            ]
            st.dataframe(shootout_related[['date', 'home_team', 'away_team', 'winner']].drop_duplicates())

            st.subheader("🧾 Quốc gia đổi tên")
            unique_teams = set(filtered_goals['team'].unique())
            old_names = former_names[former_names['current'].isin(unique_teams)]
            if not old_names.empty:
                st.dataframe(old_names)
            else:
                st.info("Không có bản ghi đổi tên.")
    else:
        st.info("📝 Nhập tên cầu thủ ở sidebar.")

# ============ TRA CỨU QUỐC GIA ============
else:
    country_name = st.sidebar.text_input("Nhập tên quốc gia (ví dụ: Brazil)")

    if country_name:
        norm_country = normalize(country_name)

        st.subheader(f"📈 Tổng quan kết quả thi đấu của {country_name}")
        matched_results = results[
            (results['home_team'].str.lower() == norm_country) | (results['away_team'].str.lower() == norm_country)
        ]
        if matched_results.empty:
            st.warning("❌ Không tìm thấy quốc gia.")
        else:
            st.markdown(f"- Số trận đã thi đấu: **{len(matched_results)}**")
            home_wins = matched_results[
                (matched_results['home_team'].str.lower() == norm_country) &
                (matched_results['home_score'] > matched_results['away_score'])
            ]
            away_wins = matched_results[
                (matched_results['away_team'].str.lower() == norm_country) &
                (matched_results['away_score'] > matched_results['home_score'])
            ]
            st.markdown(f"- Trận thắng: **{len(home_wins) + len(away_wins)}**")

            st.subheader("📄 Danh sách các trận đấu")
            st.dataframe(matched_results[['date', 'home_team', 'away_team', 'home_score', 'away_score', 'tournament']])

            st.subheader("⚽ Các bàn thắng của quốc gia này")
            country_goals = goalscorers[goalscorers['team'].str.lower() == norm_country]
            st.markdown(f"- Số bàn thắng: **{len(country_goals)}**")
            st.dataframe(country_goals[['date', 'scorer', 'minute', 'own_goal', 'penalty']])

            st.subheader("🎯 Trận đấu có loạt sút luân lưu")
            shootout_matches = shootouts[
                (shootouts['home_team'].str.lower() == norm_country) |
                (shootouts['away_team'].str.lower() == norm_country)
            ]
            st.dataframe(shootout_matches[['date', 'home_team', 'away_team', 'winner']])

            st.subheader("🧾 Tên gọi cũ của quốc gia")
            former = former_names[former_names['current'].str.lower() == norm_country]
            if not former.empty:
                st.dataframe(former)
            else:
                st.info("Không có bản ghi đổi tên.")
    else:
        st.info("📝 Nhập tên quốc gia ở sidebar.")
