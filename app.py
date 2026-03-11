"""
Talking Rabbitt — Conversational Data Intelligence Platform
Premium MVP with LLM-powered analytics, auto-visualization, and animated UI.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from styles import CUSTOM_CSS
from analytics import (
    execute_llm_analysis, execute_local_analysis, generate_suggestions,
    get_quality_report, try_parse_dates, get_df_summary, fmt_num, style_chart, CHART_COLORS
)

# ─── Page Config ───
st.set_page_config(page_title="Talking Rabbitt — Talk to Your Data", page_icon="🐇", layout="wide", initial_sidebar_state="expanded")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ─── Session State ───
for key in ["messages", "df", "file_name"]:
    if key not in st.session_state:
        st.session_state[key] = [] if key == "messages" else None

# ─── Sidebar ───
with st.sidebar:
    st.markdown("## 🐇 Talking Rabbitt")
    st.caption("Conversational Data Intelligence")
    st.divider()

    st.markdown("##### 🔑 AI Configuration")
    api_key = st.text_input("Google Gemini API Key", type="password", placeholder="Paste your API key…",
                            help="Free at ai.google.dev", key="api_input")
    if api_key:
        st.session_state.gemini_key = api_key
        st.success("✅ AI active — powered by Gemini")
    else:
        st.info("💡 Works locally too. Add key for full AI power.")
    st.divider()

    st.markdown("##### 📁 Upload Data")
    uploaded = st.file_uploader("Drop CSV / Excel", type=["csv", "xlsx", "xls"])
    use_sample = st.checkbox("🎯 Use big sample data (5000 rows)", value=False)

    if uploaded:
        try:
            df = pd.read_csv(uploaded) if uploaded.name.endswith('.csv') else pd.read_excel(uploaded)
            st.session_state.df = try_parse_dates(df)
            st.session_state.file_name = uploaded.name
            st.success(f"✅ **{uploaded.name}** loaded")
        except Exception as e:
            st.error(f"Error: {e}")
    elif use_sample:
        try:
            import os
            path = os.path.join(os.path.dirname(__file__), "big_sample_data.csv")
            if not os.path.exists(path):
                path = os.path.join(os.path.dirname(__file__), "sample_data.csv")
            df = pd.read_csv(path)
            st.session_state.df = try_parse_dates(df)
            st.session_state.file_name = os.path.basename(path)
            st.success(f"✅ Sample loaded ({len(df):,} rows)")
        except Exception as e:
            st.error(f"Sample not found: {e}")

    if st.session_state.df is not None:
        st.divider()
        st.markdown("##### 📋 Data Quality")
        q = get_quality_report(st.session_state.df)
        if q["completeness"] >= 95: badge = '<span class="badge-excellent">Excellent</span>'
        elif q["completeness"] >= 80: badge = '<span class="badge-good">Good</span>'
        else: badge = '<span class="badge-poor">Needs Attention</span>'
        st.markdown(f"Completeness: **{q['completeness']}%** {badge}", unsafe_allow_html=True)
        st.caption(f"{q['rows']:,} rows · {q['cols']} cols · {q['missing']:,} missing · {q['dupes']:,} dupes")
        if q["missing_cols"]:
            with st.expander("Missing Values"):
                for c, v in q["missing_cols"].items(): st.caption(f"**{c}**: {v} ({v/q['rows']*100:.1f}%)")

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    with col_b:
        if st.button("📤 New Data", use_container_width=True):
            st.session_state.df = None
            st.session_state.messages = []
            st.session_state.file_name = None
            st.rerun()

    st.markdown('<div style="text-align:center;color:#475569;font-size:0.7rem;padding-top:1rem;">Talking Rabbitt v2.0 · Built for Rabbit AI</div>', unsafe_allow_html=True)


# ─── Hero ───
st.markdown("""
<div class="hero-container">
    <div class="hero-title">🐇 Talking Rabbitt</div>
    <div class="hero-sub">Upload your data · Ask any question · Get instant answers with charts</div>
</div>
""", unsafe_allow_html=True)


# ─── No Data State ───
if st.session_state.df is None:
    st.markdown("---")
    c1, c2, c3, c4 = st.columns(4)
    steps = [("01", "📤", "Upload CSV or Excel"), ("02", "💬", "Ask in plain English"),
             ("03", "📊", "Get instant charts"), ("04", "🔮", "Discover insights")]
    for col, (num, icon, text) in zip([c1, c2, c3, c4], steps):
        with col:
            st.markdown(f'<div class="step-card"><div class="step-num">{num}</div><div class="step-icon">{icon}</div><div class="step-text">{text}</div></div>', unsafe_allow_html=True)
    st.markdown("")
    st.info("👈 **Upload a CSV** in the sidebar or check **'Use big sample data'** to get started instantly!")
    st.stop()


# ─── Data Loaded State ───
df = st.session_state.df
nums = df.select_dtypes(include='number').columns.tolist()
cats = df.select_dtypes(include='object').columns.tolist()
dates = df.select_dtypes(include='datetime64').columns.tolist()

# ─── KPI Cards ───
st.markdown("")
k_cols = st.columns(5)
kpis = []
kpis.append(("📋", f"{df.shape[0]:,}", "Total Rows"))
kpis.append(("📐", f"{df.shape[1]}", "Columns"))
if nums:
    kpis.append(("💰", fmt_num(df[nums[0]].sum()), f"Total {nums[0]}"))
    if len(nums) >= 2: kpis.append(("📊", fmt_num(df[nums[1]].mean()), f"Avg {nums[1]}"))
    else: kpis.append(("📊", fmt_num(df[nums[0]].mean()), f"Avg {nums[0]}"))
else:
    kpis.append(("💰", "—", "Value")); kpis.append(("📊", "—", "Average"))
if cats: kpis.append(("🏷️", f"{df[cats[0]].nunique()}", f"{cats[0]} Types"))
else: kpis.append(("🏷️", "—", "Categories"))

for col, (icon, val, label) in zip(k_cols, kpis):
    with col:
        st.markdown(f'<div class="glass-card"><div class="card-icon">{icon}</div><div class="card-value">{val}</div><div class="card-label">{label}</div></div>', unsafe_allow_html=True)

st.markdown("")

# ─── Tabs: Chat + Dashboard + Data ───
tab_chat, tab_dash, tab_data = st.tabs(["💬 Chat with Data", "📊 Auto Dashboard", "📄 Data Explorer"])

# ═══ TAB: Chat ═══
with tab_chat:
    # Smart suggestions (only if no messages yet)
    if not st.session_state.messages:
        st.markdown("#### 💡 Start with a question")
        suggestions = generate_suggestions(df)
        s_cols = st.columns(4)
        for i, sug in enumerate(suggestions[:8]):
            with s_cols[i % 4]:
                if st.button(f"→ {sug}", key=f"s_{i}", use_container_width=True):
                    st.session_state.messages.append({"role": "user", "content": sug})
                    key = st.session_state.get("gemini_key", "")
                    res = execute_llm_analysis(sug, df, st.session_state.messages, key) if key else execute_local_analysis(sug, df)
                    st.session_state.messages.append({"role": "assistant", "content": res["answer"], "chart": res.get("chart")})
                    st.rerun()
        st.markdown("---")

    # Chat history
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user"><div class="chat-label">You</div><div class="chat-content">{msg["content"]}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bot"><div class="chat-label">🐇 Rabbitt</div><div class="chat-content">{msg["content"]}</div></div>', unsafe_allow_html=True)
            if msg.get("chart") is not None:
                st.plotly_chart(msg["chart"], use_container_width=True, key=f"chart_{id(msg)}")

    # Chat input
    query = st.chat_input("Ask me anything about your data… 🐇")
    if query:
        st.session_state.messages.append({"role": "user", "content": query})
        st.markdown(f'<div class="chat-user"><div class="chat-label">You</div><div class="chat-content">{query}</div></div>', unsafe_allow_html=True)
        with st.spinner("🐇 Analyzing…"):
            key = st.session_state.get("gemini_key", "")
            res = execute_llm_analysis(query, df, st.session_state.messages, key) if key else execute_local_analysis(query, df)
        st.markdown(f'<div class="chat-bot"><div class="chat-label">🐇 Rabbitt</div><div class="chat-content">{res["answer"]}</div></div>', unsafe_allow_html=True)
        if res.get("chart"): st.plotly_chart(res["chart"], use_container_width=True)
        st.session_state.messages.append({"role": "assistant", "content": res["answer"], "chart": res.get("chart")})


# ═══ TAB: Auto Dashboard ═══
with tab_dash:
    st.markdown("#### 📊 Auto-Generated Dashboard")
    st.caption("Intelligent charts generated from your data — no configuration needed.")
    st.markdown("")

    d_cols = st.columns(2)

    # Chart 1: Top categories/groups by value
    if cats and nums:
        with d_cols[0]:
            try:
                grp = df.groupby(cats[0])[nums[0]].sum().sort_values(ascending=True).tail(10)
                # Calculate needed height — at least 400px, or 40px per bar
                needed_height = max(400, len(grp) * 50)
                fig = px.bar(x=grp.values, y=grp.index, orientation='h',
                            title=f"Top {cats[0]} by {nums[0]}",
                            labels={"x": nums[0], "y": cats[0]}, text_auto=True,
                            height=needed_height)
                fig.update_traces(marker_color=CHART_COLORS[0], textposition='outside')
                st.plotly_chart(style_chart(fig), use_container_width=True)
            except Exception as e:
                st.warning(f"Could not render chart: {e}")

    # Chart 2: Distribution pie
    if cats:
        with d_cols[1]:
            try:
                dist = df[cats[0]].value_counts().head(8)
                fig = px.pie(values=dist.values, names=dist.index,
                            title=f"Distribution of {cats[0]}", hole=0.45)
                fig.update_traces(textinfo='percent+label')
                st.plotly_chart(style_chart(fig), use_container_width=True)
            except Exception as e:
                st.warning(f"Could not render chart: {e}")

    d_cols2 = st.columns(2)

    # Chart 3: Time trend
    if dates and nums:
        with d_cols2[0]:
            try:
                dcol = dates[0]
                df_temp = df.copy()
                df_temp['_month'] = df_temp[dcol].dt.to_period('M').astype(str)
                trend = df_temp.groupby('_month')[nums[0]].sum()
                fig = px.line(x=trend.index, y=trend.values,
                             title=f"{nums[0]} Monthly Trend", markers=True,
                             labels={"x": "Month", "y": nums[0]})
                fig.update_traces(line=dict(width=3, color=CHART_COLORS[2]), marker=dict(size=7))
                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(style_chart(fig), use_container_width=True)
            except Exception as e:
                st.warning(f"Could not render trend chart: {e}")
    elif len(nums) >= 2:
        with d_cols2[0]:
            try:
                sample_df = df.sample(min(500, len(df)))
                fig = px.scatter(sample_df, x=nums[0], y=nums[1],
                                title=f"{nums[0]} vs {nums[1]}", opacity=0.6)
                st.plotly_chart(style_chart(fig), use_container_width=True)
            except Exception as e:
                st.warning(f"Could not render scatter chart: {e}")

    # Chart 4: Box plot or correlation heatmap
    if cats and nums and len(nums) >= 2:
        with d_cols2[1]:
            try:
                top_cats = df[cats[0]].value_counts().head(8).index.tolist()
                fig = px.box(df[df[cats[0]].isin(top_cats)], x=cats[0], y=nums[0],
                            title=f"{nums[0]} Distribution by {cats[0]}", color=cats[0])
                st.plotly_chart(style_chart(fig), use_container_width=True)
            except Exception as e:
                st.warning(f"Could not render box chart: {e}")
    elif len(nums) >= 3:
        with d_cols2[1]:
            try:
                corr = df[nums[:6]].corr()
                fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="Purples",
                               title="Correlation Matrix")
                st.plotly_chart(style_chart(fig), use_container_width=True)
            except Exception as e:
                st.warning(f"Could not render heatmap: {e}")

    # Chart 5: Multi-category grouped bar (replaced sunburst to avoid Plotly 6 bug)
    if len(cats) >= 2 and nums:
        st.markdown("")
        try:
            grp = df.groupby([cats[0], cats[1]])[nums[0]].sum().reset_index()
            top_primary = df.groupby(cats[0])[nums[0]].sum().nlargest(8).index.tolist()
            grp_filtered = grp[grp[cats[0]].isin(top_primary)]
            fig = px.bar(grp_filtered, x=cats[0], y=nums[0], color=cats[1], barmode='group',
                        title=f"{nums[0]} by {cats[0]} & {cats[1]}")
            st.plotly_chart(style_chart(fig), use_container_width=True)
        except Exception as e:
            st.warning(f"Could not render grouped chart: {e}")
    elif cats and len(nums) >= 2:
        st.markdown("")
        try:
            grp = df.groupby(cats[0])[nums[:4]].sum()
            fig = go.Figure()
            for i, col in enumerate(grp.columns):
                fig.add_trace(go.Bar(name=col, x=grp.index, y=grp[col]))
            fig.update_layout(barmode='group', title=f"Multi-Metric Comparison by {cats[0]}")
            st.plotly_chart(style_chart(fig), use_container_width=True)
        except Exception as e:
            st.warning(f"Could not render comparison chart: {e}")


# ═══ TAB: Data Explorer ═══
with tab_data:
    st.markdown("#### 📄 Data Explorer")
    d1, d2 = st.columns([3, 1])
    with d1:
        search = st.text_input("🔍 Filter data (type to search any column)", placeholder="e.g. North, Electronics, Laptop…")
    with d2:
        rows_to_show = st.selectbox("Rows", [25, 50, 100, 500, "All"], index=1)

    display_df = df.copy()
    if search:
        mask = display_df.astype(str).apply(lambda x: x.str.contains(search, case=False, na=False)).any(axis=1)
        display_df = display_df[mask]
        st.caption(f"Showing **{len(display_df):,}** of {len(df):,} rows matching '{search}'")

    n_rows = len(display_df) if rows_to_show == "All" else int(rows_to_show)
    st.dataframe(display_df.head(n_rows), use_container_width=True, height=500)

    st.markdown("")
    ex1, ex2, ex3 = st.columns(3)
    with ex1:
        st.markdown("**Column Types**")
        for col in df.columns:
            dtype = str(df[col].dtype)
            icon = "🔢" if "int" in dtype or "float" in dtype else "📅" if "date" in dtype else "📝"
            st.caption(f"{icon} **{col}** — {dtype}")
    with ex2:
        st.markdown("**Statistics**")
        if nums:
            st.dataframe(df[nums].describe().round(2), use_container_width=True, height=300)
    with ex3:
        st.markdown("**Unique Values**")
        for col in cats[:6]:
            st.caption(f"**{col}**: {df[col].nunique()} unique")
            if df[col].nunique() <= 15:
                st.caption(f"  ↳ {', '.join(df[col].unique().astype(str)[:10])}")
