import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime

# --- Page Setup ---
st.set_page_config(page_title="Wellness Within Reach", layout="wide")

# --- CSS Styling ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

h1, h2, h3, h4, h5, h6, p, li { font-family: 'Poppins', sans-serif !important; }

[data-testid="stAppViewContainer"] { background: linear-gradient(to bottom, #000000, #191970); min-height: 100vh; }
[data-testid="stSidebar"] { background-color: #f0f0f0 !important; }
[data-testid="stSidebar"] * { color: #000000 !important; }

.stButton>button { background: linear-gradient(90deg, #6bd57f, #2E8B57); color: white; font-weight: bold; border-radius: 12px; padding: 0.6rem 1.2rem; }

.diary-card { background: linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.03)); border: 1px solid rgba(255,255,255,0.08); padding: 14px; border-radius: 12px; margin-bottom: 12px; color: #ffffff; }
.diary-card h4 { margin: 0 0 6px 0; }
.diary-card p { margin: 4px 0; color: rgba(255,255,255,0.9); }
</style>
""", unsafe_allow_html=True)

# --- Sidebar Navigation ---
st.sidebar.title("🌱 Wellness Menu")
page = st.sidebar.radio("Go to:", [
    "🏠 Home", 
    "🏋️ Health Check", 
    "🎯 Set Goals", 
    "📊 Progress & Insights", 
    "📝 Exercising Diary", 
    "📚 Citations & Credits"
])

# --- SESSION STATE INIT ---
if "custom_goals" not in st.session_state: st.session_state.custom_goals = []
if "completed_goals" not in st.session_state: st.session_state.completed_goals = []
if "goal_input" not in st.session_state: st.session_state.goal_input = ""
if "exercise_log" not in st.session_state: st.session_state.exercise_log = []
if "health_snapshot" not in st.session_state: st.session_state.health_snapshot = {}
if "progress_snapshot" not in st.session_state: st.session_state.progress_snapshot = {}

# --- Function: Calculate BMI, BMR, TDEE ---
def calculate_bmr(weight, height, age, gender):
    if gender == "Male":
        return 88.36 + (13.4 * weight) + (4.8 * height) - (5.7 * age)
    else:
        return 447.6 + (9.2 * weight) + (3.1 * height) - (4.3 * age)

def calculate_tdee(bmr, activity_factor):
    return bmr * activity_factor

# --- HOME PAGE ---
if page == "🏠 Home":
    st.title("💚 Wellness Within Reach")
    st.markdown("""
    <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 15px;">
        <h3 style="color: #6bd57f;">Welcome to <b>Wellness Within Reach</b>!</h3>
        <p style="font-size:16px; color:white;">
        A calm, relaxing wellness platform. The goal is to help you build a more balanced lifestyle.
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""<div style="background:#6bd57f; padding:15px; border-radius:10px; color:white; text-align:center;">
                       <h4>🧮 Health Check</h4><p>Calculate BMI & lifestyle stats</p></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div style="background:#2E8B57; padding:15px; border-radius:10px; color:white; text-align:center;">
                       <h4>🎯 Set Goals</h4><p>Personalize your wellness targets</p></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div style="background:#4CAF50; padding:15px; border-radius:10px; color:white; text-align:center;">
                       <h4>📊 Progress</h4><p>Visualize your daily habits</p></div>""", unsafe_allow_html=True)

    st.image("https://cdn.pixabay.com/photo/2017/02/15/10/39/wellness-2061506_1280.jpg", use_container_width=True)
    st.markdown("""
    <div style="background: rgba(255,255,255,0.1); padding:15px; border-radius:12px; text-align:center;">
        <h4 style="color:#ffffff;">🌟 Start your journey today and take control of your wellness!</h4>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

# --- HEALTH CHECK PAGE ---
elif page == "🏋️ Health Check":
    st.markdown("## 🏥 Health & Lifestyle Check")
    st.write("Enter your details and click **Check Results** to see your health insights.")

    col1, col2 = st.columns(2)
    with col1:
        height = st.number_input("Height (cm)", 100, 250, 165)
        weight = st.number_input("Weight (kg)", 20, 200, 60)
        age = st.number_input("Age", 10, 100, 16)
        gender = st.selectbox("Gender", ["Male", "Female"])
    with col2:
        sleep = st.number_input("Sleep (hours/night)", 0.0, 24.0, 7.0)
        screen = st.number_input("Screen Time (hours/day)", 0.0, 24.0, 6.0)
        exercise = st.number_input("Exercise (hours/week)", 0.0, 30.0, 3.0)
        activity_factor = st.selectbox("Activity Level", [
            ("Sedentary", 1.2),
            ("Lightly active", 1.375),
            ("Moderately active", 1.55),
            ("Very active", 1.725)
        ], format_func=lambda x: x[0])

    if st.button("✅ Check Results"):
        bmi = weight / ((height / 100) ** 2)
        bmr = calculate_bmr(weight, height, age, gender)
        tdee = calculate_tdee(bmr, activity_factor[1])

        st.metric(label="Your BMI", value=f"{bmi:.1f}")
        st.metric(label="Your TDEE", value=f"{tdee:.0f} kcal/day")

        st.session_state.health_snapshot = {
            "height": height, "weight": weight, "age": age, "sleep": sleep, 
            "screen": screen, "exercise": exercise, "bmi": round(bmi, 1), "tdee": round(tdee, 1)
        }

        # --- Percent Difference from Ideal Values ---
        ideal_sleep = 8
        ideal_screen = 4
        ideal_exercise = 5

        def percent_change(actual, ideal):
            return round(((actual - ideal) / ideal) * 100, 1)

        sleep_change = percent_change(sleep, ideal_sleep)
        screen_change = percent_change(screen, ideal_screen)
        exercise_change = percent_change(exercise, ideal_exercise)

        st.markdown("---")
        st.subheader("📊 Percent Change from Ideal Lifestyle")

        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Sleep Deviation", f"{sleep_change}%", "from 8 hrs")
        col_b.metric("Screen Time Deviation", f"{screen_change}%", "from 4 hrs")
        col_c.metric("Exercise Deviation", f"{exercise_change}%", "from 5 hrs")

        st.caption("Negative % means you're below the ideal target, positive % means above ideal levels.")

        # --- Health Suggestions based on BMI ---
        st.markdown("---")
        if bmi < 18.5:
            st.warning("⚠️ Underweight: Focus on nutrient-rich foods and muscle-building exercise.")
        elif 18.5 <= bmi <= 24.9:
            st.success("✅ Healthy range! Keep balance and consistency.")
        elif 25 <= bmi <= 29.9:
            st.warning("⚠️ Slightly overweight: Increase activity and manage portions.")
        else:
            st.error("🚨 Obese range: Consider gradual adjustments.")

        st.markdown("---")
        st.caption("Tip: BMI, TDEE, and lifestyle percent change will give you a nice overall wellness overview.")


# --- SET GOALS PAGE ---
elif page == "🎯 Set Goals":
    st.markdown("## 🎯 Define Your Wellness Goals")
    st.write("Add your **logical, healthy goals** below. You can check off or delete them.")
    # same code unchanged
    with st.form("add_goal_form", clear_on_submit=True):
        new_goal = st.text_input("Add a custom goal (e.g., 'Drink 2L water daily')")
        submitted = st.form_submit_button("➕ Add Goal")
        if submitted and new_goal.strip():
            st.session_state.custom_goals.append(new_goal.strip())
            st.session_state.completed_goals.append(False)

    if st.session_state.custom_goals:
        st.markdown("---")
        st.subheader("Your Goals")
        with st.form("goals_form"):
            delete_indices = []
            for i, goal in enumerate(st.session_state.custom_goals):
                col1, col2 = st.columns([0.85, 0.15])
                with col1:
                    st.session_state.completed_goals[i] = st.checkbox(goal, value=st.session_state.completed_goals[i], key=f"chk_{i}")
                with col2:
                    if st.form_submit_button(f"🗑️ Delete {i}"):
                        delete_indices.append(i)
            update = st.form_submit_button("Update Goals")
            if delete_indices:
                for idx in reversed(delete_indices):
                    st.session_state.custom_goals.pop(idx)
                    st.session_state.completed_goals.pop(idx)

        completed_count = sum(st.session_state.completed_goals)
        total_goals = len(st.session_state.custom_goals)
        progress = completed_count / total_goals if total_goals > 0 else 0
        st.progress(progress)
        st.write(f"Completed {completed_count} of {total_goals} goals ({int(progress * 100)}%)")
        st.info("💡 Update daily and reflect on your achievements!")

# --- PROGRESS PAGE ---
# --- PROGRESS PAGE ---
elif page == "📊 Progress & Insights":
    st.markdown("## 📈 Your Daily Habits Visualization")
    st.write("Update your wellness data below, then click **Check Progress** to view your chart and record it in your diary.")

    health = st.session_state.get("health_snapshot", {})
    age = health.get("age", None)

    if age is None:
        st.warning("⚠️ Please complete the **Health Check** page first so we know your age!")
    else:
        # --- Define age-based ideal values ---
        if age < 13:
            ideals = {"sleep": 9.5, "water": 1.8, "screen": 2.5, "exercise": 7}
        elif 13 <= age <= 19:
            ideals = {"sleep": 8.5, "water": 2.5, "screen": 3, "exercise": 5}
        elif 20 <= age <= 39:
            ideals = {"sleep": 8, "water": 2.2, "screen": 4, "exercise": 4}
        elif 40 <= age <= 59:
            ideals = {"sleep": 7.5, "water": 2.0, "screen": 4.5, "exercise": 3}
        else:
            ideals = {"sleep": 7, "water": 1.8, "screen": 5, "exercise": 2.5}

        # --- Input Sliders ---
        sleep = st.slider("Average Sleep (hours/night)", 0.0, 12.0, 7.0)
        water = st.slider("Daily Water Intake (liters)", 0.0, 5.0, 2.0)
        screen = st.slider("Screen Time (hours/day)", 0.0, 12.0, 6.0)
        exercise = st.slider("Exercise Time (hours/week)", 0.0, 20.0, 4.0)

        # --- When User Checks Progress ---
        if st.button("📊 Check Progress"):
            # DataFrame for chart
            df = pd.DataFrame({
                "Category": ["Sleep", "Water", "Screen Time", "Exercise"],
                "Your Data": [sleep, water, screen, exercise],
                "Ideal": [ideals["sleep"], ideals["water"], ideals["screen"], ideals["exercise"]]
            })

            # Chart
            base = alt.Chart(df).encode(x=alt.X("Category:N", sort=None))
            bars_user = base.mark_bar(size=40, color="#2E8B57").encode(y="Your Data:Q", tooltip=["Category", "Your Data"])
            bars_ideal = base.mark_bar(size=20, color="#6bd57f", opacity=0.6).encode(y="Ideal:Q", tooltip=["Category", "Ideal"])
            st.altair_chart(bars_user + bars_ideal, use_container_width=True)

            # --- Deviation Calculations ---
            def deviation(user, ideal):
                return abs(user - ideal) / ideal * 100 if ideal != 0 else 0

            deviations = {
                "Sleep": deviation(sleep, ideals["sleep"]),
                "Water": deviation(water, ideals["water"]),
                "Screen Time": deviation(screen, ideals["screen"]),
                "Exercise": deviation(exercise, ideals["exercise"]),
            }

            total_dev = sum(deviations.values()) / len(deviations)
            score = max(0, 100 - total_dev)

            st.markdown("---")
            st.subheader("🎯 Your Progress Summary")
            st.progress(score / 100)
            st.write(f"Overall Wellness Score: **{score:.1f}%**")

            # --- Individual Feedback ---
            st.markdown("### 🧭 How Far Are You From Your Ideal Stats?")
            for factor, dev in deviations.items():
                if dev < 10:
                    st.success(f"🟢 {factor}: {dev:.1f}% off ideal — amazing consistency!")
                elif dev < 25:
                    st.warning(f"🟡 {factor}: {dev:.1f}% off ideal — just a small tune-up away!")
                else:
                    st.error(f"🔴 {factor}: {dev:.1f}% off ideal — try adjusting your routine bit by bit.")

            # --- Save to Diary (same format as Exercising Diary) ---
            st.session_state.progress_snapshot = {
                "sleep": sleep, "water": water, "screen": screen, "exercise": exercise, "score": round(score, 1)
            }
            new_entry = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "entry": "Progress update recorded automatically.",
                "health": st.session_state.get("health_snapshot", {}),
                "progress": st.session_state.progress_snapshot
            }
            st.session_state.exercise_log.append(new_entry)
            st.success("Progress recorded in your diary successfully!")

            st.caption("Tip: These numbers are not judgments, they guide you toward a more balanced lifestyle 🌿")



# --- EXERCISING DIARY PAGE ---
elif page == "📝 Exercising Diary":
    st.markdown("## 📝 Exercising Diary")
    st.write("Reflect on your self and see how your stats progress over time:")

    with st.form("diary_form", clear_on_submit=True):
        new_entry = st.text_area("Today's Reflection")
        submitted = st.form_submit_button("➕ Finish your journal for the day")
        if submitted and new_entry.strip():
            entry = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "entry": new_entry.strip(),
                "health": st.session_state.get("health_snapshot", {}),
                "progress": st.session_state.get("progress_snapshot", {})
            }
            st.session_state.exercise_log.append(entry)
            st.success("Journal saved successfully!")

    if st.session_state.exercise_log:
        st.markdown("---")
        st.subheader("📖 Your Wellness Journal")
        for log in reversed(st.session_state.exercise_log):
            health = log.get("health", {})
            prog = log.get("progress", {})
            st.markdown(f"""
            <div class="diary-card">
                <h4>🗓️ {log['date']}</h4>
                <p><b>Journal:</b> {log['entry']}</p>
                <hr style="border: 1px solid rgba(255,255,255,0.12)">
                <p><b>Health Snapshot:</b> BMI: {health.get('bmi','N/A')}, TDEE: {health.get('tdee','N/A')} kcal/day, Sleep: {health.get('sleep','N/A')}h, Screen: {health.get('screen','N/A')}h/day</p>
                <p><b>Progress Snapshot:</b> Sleep: {prog.get('sleep','N/A')}h, Water: {prog.get('water','N/A')}L, Exercise: {prog.get('exercise','N/A')}h/week</p>
            </div>
            """, unsafe_allow_html=True)

# --- CITATIONS & CREDITS PAGE ---
elif page == "📚 Citations & Credits":
    st.markdown("## 📚 Citations & Credits")
    st.markdown("""

    **Works Cited**
    - Mayo Clinic Staff. *“Basal Metabolic Rate (BMR) and Total Daily Energy Expenditure (TDEE).”* Mayo Clinic, 2024, www.mayoclinic.org.
    - Centers for Disease Control and Prevention. *“Water & Nutrition.”* CDC, 2024, www.cdc.gov/nutrition/data-statistics/plain-water-the-healthier-choice.html.
    - World Health Organization. *“Physical Activity Fact Sheet.”* WHO, 2024, www.who.int/news-room/fact-sheets/detail/physical-activity.
    - Harvard Health Publishing. *“How Much Sleep Do You Really Need?”* Harvard Medical School, 2023, www.health.harvard.edu.
    - National Institutes of Health. *“Screen Time and Health.”* NIH, 2023, www.nih.gov/health-information/screen-time.
    """)

    st.markdown("---")
    st.caption("Developed by Kat and Team • 2025 • Wellness Within Reach 🌿")
