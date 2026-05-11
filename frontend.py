import streamlit as st
import pandas as pd
import warnings
from trial_new import JobMarketIntelligence

warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Job Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2rem;
        color: #A0522D !important;
        text-align: center;
        margin-bottom: 1.5rem;
        font-weight: bold;
    }
    .section-header {
        font-size: 1.3rem;
        color: #5D4037;
        margin-bottom: 0;
        font-weight: bold;
        text-align: center;
    }
    .info-box {
        background-color: #FFF9C4;
        padding: 1rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        color: #5D4037;
        border-left: 5px solid #A0522D;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    }
    .insight-box {
        background-color: #DEB887;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        color: #5D4037;
        font-weight: bold;
        border-left: 5px solid #8B4513;
    }
    .skill-item {
        margin: 0.5rem 0;
        padding: 0.2rem 0;
    }
    .stApp {
        background: #F5DEB3;
    }
    [data-testid="stSidebar"] {
        background: #DEB887;
    }
    [data-testid="stSidebar"] * {
        color: #5D4037 !important;
    }
    hr {
        margin: 0.5rem 0;
        border-color: #DEB887;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'jmi' not in st.session_state:
    with st.spinner('🚀 Loading job market data...'):
        st.session_state.jmi = JobMarketIntelligence("cleaned_data.csv")
        st.session_state.loaded = True

jmi = st.session_state.jmi

# ==================== SIDEBAR ====================
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/job.png", width=80)
    st.title("🎯 Navigation")

    page = st.radio(
        "Choose a section:",
        ["💡 Personal Recommendations", "🏠 Dashboard", "📈 Skill Analysis", "🎯 Skill Gaps",
         "🚀 Emerging Skills", "⭐ Hiring Priorities"]
    )

    st.divider()

    # Global filters
    st.subheader("🔍 Filters")
    countries = ['All'] + sorted(jmi.df['country'].dropna().unique().tolist())
    selected_country = st.selectbox("Country", countries)

    skill_types = ['languages', 'frameworks', 'databases', 'platforms']
    selected_skill_type = st.selectbox("Skill Type", skill_types)

# ==================== PAGE 1: DASHBOARD ====================
if page == "🏠 Dashboard":
    # BOX JUDUL UTAMA
    st.markdown("""
    <div class="info-box">
        <div class="main-header">📊 Job Market Intelligence Dashboard</div>
    </div>
    """, unsafe_allow_html=True)

    # BOX SUBTITLE (Key Metrics)
    st.markdown("""
    <div class="info-box">
        <div class="section-header">📈 Key Metrics</div>
    </div>
    """, unsafe_allow_html=True)

    # ISI Key Metrics (tanpa box)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Developers", f"{len(jmi.df):,}")
    with col2:
        st.metric("Countries", jmi.df['country'].nunique())
    with col3:
        top_lang = jmi.get_top_skills('languages', 1).index[0]
        st.metric("Most Popular", top_lang)
    with col4:
        total_skills = jmi.df['skills_languages'].dropna().str.split(';').explode().nunique()
        st.metric("Unique Skills", total_skills)

    # BOX JUDUL Top Job Titles
    st.markdown("""
    <div class="info-box">
        <div class="section-header">💼 Top Job Titles</div>
    </div>
    """, unsafe_allow_html=True)

    # ISI Top Job Titles (tanpa box)
    top_titles = jmi.get_top_job_titles(10)
    for i, (title, count) in enumerate(top_titles.items(), 1):
        st.markdown(f'{i}. **{title}** — {count:,} developers')

    # BOX JUDUL Top Programming Languages
    st.markdown("""
    <div class="info-box">
        <div class="section-header">🛠️ Top Programming Languages</div>
    </div>
    """, unsafe_allow_html=True)

    # ISI Top Programming Languages (tanpa box)
    if selected_country == 'All':
        top_skills = jmi.get_top_skills(selected_skill_type, 10)
    else:
        top_skills = jmi.get_skills_by_country(selected_country, selected_skill_type, 10)
    for i, (skill, count) in enumerate(top_skills.items(), 1):
        st.markdown(f'{i}. **{skill}** — {count:,} developers')

# ==================== PAGE 2: SKILL ANALYSIS ====================
elif page == "📈 Skill Analysis":
    col1, col2 = st.columns(2)

    with col1:
        # BOX JUDUL
        st.markdown("""
        <div class="info-box">
            <div class="section-header">✅ Most Used Languages</div>
        </div>
        """, unsafe_allow_html=True)

        # ISI (tanpa box)
        if selected_country == 'All':
            top_skills = jmi.get_top_skills(selected_skill_type, 10)
        else:
            top_skills = jmi.get_skills_by_country(selected_country, selected_skill_type, 10)
        for i, (skill, count) in enumerate(top_skills.items(), 1):
            st.markdown(f'{i}. **{skill}** — {count:,} developers')

    with col2:
        # BOX JUDUL
        st.markdown("""
        <div class="info-box">
            <div class="section-header">🎯 Most Wanted Languages</div>
        </div>
        """, unsafe_allow_html=True)

        # ISI (tanpa box)
        if selected_country == 'All':
            want_skills = jmi.get_wanted_skills(selected_skill_type, 10)
        else:
            col_map = {
                'languages': 'wanted_languages',
                'frameworks': 'wanted_frameworks',
                'databases': 'wanted_databases',
                'platforms': 'wanted_platforms'
            }
            country_data = jmi.df[jmi.df['country'] == selected_country]
            want_skills = (country_data[col_map[selected_skill_type]]
                           .dropna()
                           .str.split(';')
                           .explode()
                           .str.strip()
                           .str.title()
                           .value_counts()
                           .head(10))
        for i, (skill, count) in enumerate(want_skills.items(), 1):
            st.markdown(f'{i}. **{skill}** — wanted by {count:,} developers')

# ==================== PAGE 3: SKILL GAPS ====================
elif page == "🎯 Skill Gaps":
    # BOX JUDUL
    st.markdown("""
    <div class="info-box">
        <div class="section-header">🎯 Skill Gap Analysis</div>
    </div>
    """, unsafe_allow_html=True)

    # BOX SUBTITLE
    st.markdown("""
    <div class="info-box">
        <div style="text-align: center; font-size: 0.9rem;">📌 Skills that are in high demand but low supply</div>
    </div>
    """, unsafe_allow_html=True)

    # ISI (tanpa box)
    gaps = jmi.get_skill_gap(selected_skill_type, 15)
    if len(gaps) > 0:
        for _, row in gaps.iterrows():
            st.markdown(f'• **{row["skill"]}** — {row["gap"]:,} more want it than have it')
        st.markdown(f"""
        <div class="insight-box">
        💡 <strong>Insight:</strong> Learn <strong>{gaps.iloc[0]['skill']}</strong> — high demand, low supply!
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("No skill gaps found for this category")

# ==================== PAGE 4: EMERGING SKILLS ====================
elif page == "🚀 Emerging Skills":
    # BOX JUDUL
    st.markdown("""
    <div class="info-box">
        <div class="section-header">🚀 Emerging Skills</div>
    </div>
    """, unsafe_allow_html=True)

    # BOX SUBTITLE
    st.markdown("""
    <div class="info-box">
        <div style="text-align: center; font-size: 0.9rem;">📈 Skills with fastest-growing demand (Want/Have ratio)</div>
    </div>
    """, unsafe_allow_html=True)

    # ISI (tanpa box)
    emerging = jmi.get_emerging_skills(selected_skill_type, 15)
    if len(emerging) > 0:
        for _, row in emerging.iterrows():
            st.markdown(f'• **{row["skill"]}** — {row["demand_ratio"]}x demand growth')
        st.markdown(f"""
        <div class="insight-box">
        💡 <strong>Insight:</strong> <strong>{emerging.iloc[0]['skill']}</strong> is growing fastest! Learn it early.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("No emerging skills identified for this category")

# ==================== PAGE 5: HIRING PRIORITIES ====================
elif page == "⭐ Hiring Priorities":
    # BOX JUDUL
    st.markdown("""
    <div class="info-box">
        <div class="section-header">⭐ Hiring Priorities</div>
    </div>
    """, unsafe_allow_html=True)

    # BOX SUBTITLE
    st.markdown("""
    <div class="info-box">
        <div style="text-align: center; font-size: 0.9rem;">🏢 What employers value most when hiring</div>
    </div>
    """, unsafe_allow_html=True)

    # ISI (tanpa box)
    country_for_hiring = selected_country if selected_country != 'All' else None
    priorities = jmi.get_hiring_priorities(country_for_hiring)

    if not priorities.empty:
        for name, pct in priorities.items():
            st.markdown(f'• **{name}** — {pct:.0f}% of employers find this important')

        st.markdown(f"""
        <div class="insight-box">
        💡 <strong>Key Insight:</strong> <strong>{list(priorities.keys())[0]}</strong> is what employers value most!
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("No hiring priority data available")

    # Add glossary
    st.markdown("---")
    with st.expander("📖 View Term Glossary"):
        st.markdown(jmi.get_glossary_text())

# ==================== PAGE 6: PERSONAL RECOMMENDATIONS ====================
elif page == "💡 Personal Recommendations":
    # BOX JUDUL
    st.markdown("""
    <div class="info-box">
        <div class="section-header">💡 Personalized Skill Recommendations</div>
    </div>
    """, unsafe_allow_html=True)

    # BOX SUBTITLE
    st.markdown("""
    <div class="info-box">
        <div style="text-align: center; font-size: 0.9rem;">🎯 Get personalized skill recommendations based on market demand</div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("user_profile"):
        # FORM (tanpa box tambahan)
        st.markdown("📝 **Tell us about yourself**")

        col1, col2 = st.columns(2)

        with col1:
            current_skills = st.text_input(
                "💻 Your current skills (comma-separated)",
                placeholder="e.g., Python, SQL, JavaScript"
            )
            career_goal = st.selectbox(
                "🎯 Career goal",
                ["Data Scientist", "Web Developer", "DevOps Engineer",
                 "Mobile Developer", "Machine Learning Engineer", "Other"]
            )

        with col2:
            target_country = st.selectbox("🌍 Target country", countries[1:])
            if career_goal == "Other":
                career_goal = st.text_input("📝 Specify your target role")

        submitted = st.form_submit_button("🎯 Get Recommendations", use_container_width=True)

    if submitted and current_skills:
        skill_list = [s.strip() for s in current_skills.split(',')]

        with st.spinner("📊 Analyzing market data..."):
            try:
                recommendations = jmi.recommend_skills(
                    skill_list,
                    career_goal if career_goal != "Other" else None,
                    target_country if target_country != "All" else None
                )

                if len(recommendations) > 0:
                    st.markdown("""
                    <div class="info-box">
                        <div class="section-header">✅ Your Recommendations</div>
                    </div>
                    """, unsafe_allow_html=True)

                    for i, (_, row) in enumerate(recommendations.iterrows(), 1):
                        if i > 1:
                            st.markdown("---")

                        score = row['demand_score']
                        if score >= 8:
                            score_emoji = "🔥"
                        elif score >= 6:
                            score_emoji = "📈"
                        else:
                            score_emoji = "⭐"

                        st.markdown(f"""
                        **{i}. {row['skill']}**  
                        {score_emoji} Demand Score: {score}/10  
                        💡 {row['reasons']}
                        """)

                    st.markdown("""
                    <div class="insight-box">
                    💡 <strong>Summary Insight:</strong><br>
                    Focus on learning the top 3 recommendations first. These skills have the highest market demand.
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.info("📭 No recommendations found. Try adding different skills.")

            except AttributeError:
                st.error("❌ Method 'recommend_skills()' not found. Please add this method to trial_new.py")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    elif submitted:
        st.warning("⚠️ Please enter your current skills first!")

# Footer
st.divider()
st.markdown("""
<p style='text-align: center; color: gray;'>
    📊 Job Market Intelligence Platform | Powered by Stack Overflow Survey Data
</p>
""", unsafe_allow_html=True)