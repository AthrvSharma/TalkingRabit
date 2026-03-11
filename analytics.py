"""
Talking Rabbitt — Analytics Engine
Handles LLM-powered analysis and local fallback analysis.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json, re, io, numpy as np

# ─── Chart Theme ───
CHART_COLORS = ["#7C3AED", "#A78BFA", "#10B981", "#F59E0B", "#3B82F6", "#EC4899", "#EF4444", "#06B6D4", "#8B5CF6", "#F97316"]
CHART_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#E2E8F0", family="Inter"),
    colorway=CHART_COLORS,
    margin=dict(l=40, r=40, t=50, b=40),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(gridcolor="rgba(124,58,237,0.08)"),
    yaxis=dict(gridcolor="rgba(124,58,237,0.08)"),
)

def style_chart(fig):
    fig.update_layout(**CHART_LAYOUT)
    return fig

def get_df_summary(df: pd.DataFrame) -> str:
    summary = f"Shape: {df.shape[0]} rows × {df.shape[1]} columns\nColumns:\n"
    for col in df.columns:
        dtype = str(df[col].dtype)
        nulls = df[col].isnull().sum()
        if pd.api.types.is_numeric_dtype(df[col]):
            summary += f"  • {col} ({dtype}): min={df[col].min()}, max={df[col].max()}, mean={df[col].mean():.2f}, nulls={nulls}\n"
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            summary += f"  • {col} ({dtype}): {df[col].min()} to {df[col].max()}, nulls={nulls}\n"
        else:
            uniq = df[col].nunique()
            top = df[col].value_counts().head(6).index.tolist()
            summary += f"  • {col} ({dtype}): {uniq} unique, top={top}, nulls={nulls}\n"
    summary += f"\nSample rows:\n{df.head(3).to_string()}\n"
    return summary

def generate_suggestions(df: pd.DataFrame) -> list:
    s = []
    nums = df.select_dtypes(include='number').columns.tolist()
    cats = df.select_dtypes(include='object').columns.tolist()
    dates = df.select_dtypes(include='datetime64').columns.tolist()
    for c in list(cats):
        try:
            pd.to_datetime(df[c].head(5), format='mixed')
            dates.append(c); cats.remove(c)
        except: pass
    if nums and cats:
        s.append(f"What is the total {nums[0]} by {cats[0]}?")
        if len(cats) > 1: s.append(f"Which {cats[1]} has the highest {nums[-1]}?")
        s.append(f"Compare {nums[0]} across different {cats[0]}")
    if dates and nums:
        s.append(f"Show the trend of {nums[0]} over time")
        s.append(f"What is the monthly breakdown of {nums[0]}?")
    if nums and len(nums) >= 2:
        s.append(f"What is the correlation between {nums[0]} and {nums[1]}?")
    if cats: s.append(f"What is the distribution of {cats[0]}?")
    s.append("Give me the top 10 insights from this data")
    s.append("Which are the bottom 5 performers?")
    return s[:8]

def get_quality_report(df):
    total = df.shape[0] * df.shape[1]
    missing = int(df.isnull().sum().sum())
    dupes = int(df.duplicated().sum())
    comp = round(((total - missing) / total) * 100, 1) if total else 0
    return {"rows": df.shape[0], "cols": df.shape[1], "missing": missing,
            "completeness": comp, "dupes": dupes,
            "missing_cols": {c: int(v) for c, v in df.isnull().sum().items() if v > 0}}

def try_parse_dates(df):
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                parsed = pd.to_datetime(df[col], format='mixed', dayfirst=False)
                if parsed.notna().sum() > len(df) * 0.5:
                    df[col] = parsed
            except: pass
    return df

def fmt_num(n):
    if abs(n) >= 1e7: return f"₹{n/1e7:.2f}Cr"
    if abs(n) >= 1e5: return f"₹{n/1e5:.2f}L"
    if abs(n) >= 1e3: return f"₹{n/1e3:.1f}K"
    return f"{n:,.2f}"


def execute_llm_analysis(query, df, messages, api_key):
    """Use Gemini to analyze data."""
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.0-flash")
        
        df_summary = get_df_summary(df)
        ctx = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in messages[-6:]])
        
        prompt = f"""You are Talking Rabbitt 🐇, an expert data analyst. Analyze data and give clear, insightful answers.

DATASET:
{df_summary}

CONVERSATION:
{ctx}

USER QUESTION: {query}

RULES:
1. Write Python code using pandas (df is the DataFrame). Create `result` variable with the answer.
2. Date columns are already parsed as datetime. Use them directly.
3. Create `chart` variable with a Plotly figure if visualization helps. Use plotly.express as px or plotly.graph_objects as go. Pick the BEST chart type:
   - Bar: category comparisons (use horizontal for many categories)
   - Line: time trends (with markers)
   - Pie/Donut: proportions (use hole=0.4 for donut)
   - Scatter: correlations (with trendline)
   - Heatmap: cross-tabulations
   - Sunburst: hierarchical data  
   - Funnel: rankings
   - Treemap: part-to-whole with hierarchy
   - Box: distributions
   - Histogram: frequency distributions
4. Make charts visually rich — add proper titles, axis labels, hover data.
5. Format numbers nicely (use Indian format: Cr/L/K for large numbers).
6. Be conversational, insightful — explain WHAT the data shows and WHY it matters.
7. If showing ranked results, include all items not just top.
8. For comparisons, include percentage differences.

Respond ONLY with valid JSON:
{{"answer": "Your markdown-formatted conversational answer", "code": "Python code defining result and optionally chart", "chart_type": "bar|line|pie|scatter|heatmap|sunburst|treemap|box|histogram|funnel|none"}}"""

        response = model.generate_content(prompt)
        text = response.text.strip()
        # Clean up any markdown code block formatting Gemini might add
        text = re.sub(r'^```(?:json)?\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        text = text.strip()
        
        parsed = json.loads(text)
        answer = parsed.get("answer", "Could not generate answer.")
        code = parsed.get("code", "")
        
        chart_fig = None
        if code:
            lvars = {"df": df.copy(), "pd": pd, "px": px, "go": go, "np": np}
            try:
                exec(code, {"__builtins__": {"range": range, "len": len, "int": int, "float": float, "str": str, "list": list, "dict": dict, "tuple": tuple, "sorted": sorted, "round": round, "abs": abs, "min": min, "max": max, "sum": sum, "enumerate": enumerate, "zip": zip, "map": map, "filter": filter, "isinstance": isinstance, "print": print, "True": True, "False": False, "None": None}}, lvars)
                chart_fig = lvars.get("chart")
                if chart_fig: style_chart(chart_fig)
            except Exception as e:
                answer += f"\n\n⚠️ *Analysis note: {str(e)[:150]}*"
        
        return {"answer": answer, "chart": chart_fig}
    
    except json.JSONDecodeError as e:
        return {"answer": f"I had trouble parsing the AI response. Please try rephrasing.\n\n*Error: {str(e)[:100]}*", "chart": None}
    except Exception as e:
        return {"answer": f"❌ Error: {str(e)[:200]}. Check your API key.", "chart": None}


def execute_local_analysis(query, df):
    """Comprehensive local analysis without LLM."""
    q = query.lower()
    nums = df.select_dtypes(include='number').columns.tolist()
    cats = df.select_dtypes(include='object').columns.tolist()
    dates = df.select_dtypes(include='datetime64').columns.tolist()
    chart = None
    answer = ""
    
    # Find referenced columns
    def find_col(col_list):
        for c in col_list:
            if c.lower().replace('_', ' ') in q or c.lower() in q: return c
        return col_list[0] if col_list else None
    
    target = find_col(nums)
    group = find_col(cats)

    # ── Summary / Overview / Insights ──
    if any(w in q for w in ["summary", "overview", "insight", "describe", "tell me about", "key finding"]):
        answer = "📊 **Dataset Overview & Key Insights**\n\n"
        answer += f"**{df.shape[0]:,}** rows × **{df.shape[1]}** columns\n\n"
        if nums:
            answer += "**Numeric Highlights:**\n"
            for c in nums[:5]:
                answer += f"- **{c}**: Total = {fmt_num(df[c].sum())} | Avg = {fmt_num(df[c].mean())} | Max = {fmt_num(df[c].max())}\n"
        if cats:
            answer += "\n**Category Breakdown:**\n"
            for c in cats[:3]:
                answer += f"- **{c}**: {df[c].nunique()} unique values\n"
        if len(nums) >= 2:
            corr = df[nums].corr()
            chart = px.imshow(corr, text_auto=".2f", color_continuous_scale="Purples", title="Correlation Heatmap")

    # ── Total / Sum ──
    elif any(w in q for w in ["total", "sum", "aggregate"]):
        if target and group:
            grp = df.groupby(group)[target].sum().sort_values(ascending=False)
            answer = f"📊 **Total {target} by {group}:**\n\n"
            for i, (n, v) in enumerate(grp.items(), 1): answer += f"{i}. **{n}**: {fmt_num(v)}\n"
            chart = px.bar(x=grp.index, y=grp.values, title=f"Total {target} by {group}", labels={"x": group, "y": target}, text_auto=True)
        elif target:
            answer = f"The total **{target}** is **{fmt_num(df[target].sum())}**"

    # ── Average / Mean ──
    elif any(w in q for w in ["average", "mean", "avg"]):
        if target and group:
            grp = df.groupby(group)[target].mean().sort_values(ascending=False)
            answer = f"📊 **Average {target} by {group}:**\n\n"
            for n, v in grp.items(): answer += f"- **{n}**: {fmt_num(v)}\n"
            chart = px.bar(x=grp.index, y=grp.values, title=f"Avg {target} by {group}", labels={"x": group, "y": target}, text_auto=True)
        elif target:
            answer = f"The average **{target}** is **{fmt_num(df[target].mean())}**"

    # ── Top / Highest / Best / Most ──
    elif any(w in q for w in ["highest", "top", "best", "largest", "most", "maximum", "greatest", "leading"]):
        if target and group:
            grp = df.groupby(group)[target].sum().sort_values(ascending=False)
            answer = f"🏆 **{group} ranked by {target}:**\n\n"
            for i, (n, v) in enumerate(grp.items(), 1):
                medal = ["🥇", "🥈", "🥉"][i-1] if i <= 3 else f"{i}."
                answer += f"{medal} **{n}**: {fmt_num(v)}\n"
            needed_height = max(400, len(grp) * 50)
            chart = px.bar(x=grp.values, y=grp.index, orientation='h', title=f"{target} by {group} (Ranked)", labels={"x": target, "y": group}, text_auto=True, height=needed_height)

    # ── Bottom / Lowest / Worst ──
    elif any(w in q for w in ["lowest", "bottom", "worst", "smallest", "least", "minimum", "poorest"]):
        if target and group:
            grp = df.groupby(group)[target].sum().sort_values(ascending=True)
            answer = f"📉 **{group} ranked by {target} (lowest first):**\n\n"
            for i, (n, v) in enumerate(grp.items(), 1): answer += f"{i}. **{n}**: {fmt_num(v)}\n"
            chart = px.bar(x=grp.values, y=grp.index, orientation='h', title=f"{target} by {group} (Lowest First)", labels={"x": target, "y": group}, text_auto=True, color_discrete_sequence=["#EF4444"])

    # ── Trend / Over time ──
    elif any(w in q for w in ["trend", "over time", "monthly", "weekly", "daily", "time series", "growth"]):
        if dates and target:
            dcol = dates[0]
            if "month" in q:
                df_temp = df.copy(); df_temp['_period'] = df_temp[dcol].dt.to_period('M').astype(str)
                grp = df_temp.groupby('_period')[target].sum()
            else:
                grp = df.groupby(dcol)[target].sum().sort_index()
            answer = f"📈 **{target} trend over time** ({len(grp)} data points)\n\nRange: {grp.index.min()} → {grp.index.max()}"
            chart = px.line(x=grp.index, y=grp.values, title=f"{target} Trend", labels={"x": "Date", "y": target}, markers=True)
            chart.update_traces(line=dict(width=3), marker=dict(size=6))

    # ── Distribution / Breakdown / Share ──
    elif any(w in q for w in ["distribution", "breakdown", "proportion", "share", "split", "composition"]):
        col = find_col(cats)
        if col:
            dist = df[col].value_counts()
            answer = f"📊 **Distribution of {col}:**\n\n"
            for n, c in dist.items(): answer += f"- **{n}**: {c} ({c/len(df)*100:.1f}%)\n"
            chart = px.pie(values=dist.values, names=dist.index, title=f"Distribution of {col}", hole=0.4)

    # ── Correlation ──
    elif any(w in q for w in ["correlation", "relationship", "scatter", "vs", "versus"]):
        if len(nums) >= 2:
            c1, c2 = nums[0], nums[1]
            corr_val = df[c1].corr(df[c2])
            answer = f"📊 **Correlation: {c1} vs {c2}**\n\nPearson correlation: **{corr_val:.3f}**\n"
            answer += "Strong positive" if corr_val > 0.7 else "Moderate positive" if corr_val > 0.3 else "Weak/No correlation" if corr_val > -0.3 else "Negative correlation"
            chart = px.scatter(df, x=c1, y=c2, title=f"{c1} vs {c2} (r={corr_val:.2f})", opacity=0.6)

    # ── Compare ──
    elif any(w in q for w in ["compare", "comparison", "difference", "versus"]):
        if target and group:
            grp = df.groupby(group)[target].agg(['sum', 'mean', 'count']).sort_values('sum', ascending=False)
            answer = f"📊 **Comparison of {target} by {group}:**\n\n"
            answer += "| {} | Total | Average | Count |\n|---|---|---|---|\n".format(group)
            for n, row in grp.iterrows(): answer += f"| **{n}** | {fmt_num(row['sum'])} | {fmt_num(row['mean'])} | {int(row['count'])} |\n"
            chart = px.bar(df, x=group, y=target, title=f"{target} by {group}", barmode='group')

    # ── Count ──
    elif any(w in q for w in ["count", "how many", "number of"]):
        if group:
            vc = df[group].value_counts()
            answer = f"📊 **Count by {group}:**\n\n"
            for n, c in vc.items(): answer += f"- **{n}**: {c:,}\n"
            answer += f"\n**Total**: {len(df):,}"
            chart = px.bar(x=vc.index, y=vc.values, title=f"Count by {group}", labels={"x": group, "y": "Count"}, text_auto=True)
        else:
            answer = f"Total records: **{len(df):,}**"

    # ── Default fallback ──
    else:
        answer = "🤔 I'm running in **local mode**. Here's what I can answer:\n\n"
        answer += "- 📊 *Totals*: \"What is the total Revenue by Region?\"\n"
        answer += "- 📈 *Trends*: \"Show the trend of Revenue over time\"\n"
        answer += "- 🏆 *Rankings*: \"Which product has the highest profit?\"\n"
        answer += "- 🥧 *Distributions*: \"What is the distribution of Category?\"\n"
        answer += "- 📉 *Averages*: \"Average revenue by channel\"\n"
        answer += "- 🔗 *Correlations*: \"Correlation between revenue and cost\"\n"
        answer += "- 🔢 *Counts*: \"How many orders per region?\"\n"
        answer += "\n💡 *Add your **free Gemini API key** in the sidebar for full AI-powered analysis that answers ANY question!*"

    if chart: style_chart(chart)
    return {"answer": answer, "chart": chart}
