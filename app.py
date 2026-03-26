import io
import os
from google import genai
from google.genai import types
import pandas as pd
import plotly.express as px
import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    .main-header {font-size: 2.2rem; font-weight: 700; color: #1f2937;}
    .sub-header  {font-size: 1rem;   color: #6b7280; margin-top: -0.5rem;}
    .stat-card   {
        background: #f9fafb; border: 1px solid #e5e7eb;
        border-radius: 0.75rem; padding: 1rem 1.25rem; margin-bottom: 0.5rem;
    }
    .stat-label  {font-size: 0.75rem; color: #6b7280; text-transform: uppercase;
                  letter-spacing: 0.05em;}
    .stat-value  {font-size: 1.5rem; font-weight: 700; color: #111827;}
    .user-msg    {background:#eff6ff; border-left:4px solid #3b82f6;
                  padding:0.75rem 1rem; border-radius:0.5rem; margin:0.5rem 0;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<p class="main-header">📊 AI Data Analyst</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">Upload a dataset and ask questions in plain English — '
    "powered by Gemini.</p>",
    unsafe_allow_html=True,
)
st.divider()

# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "df" not in st.session_state:
    st.session_state.df = None
if "file_name" not in st.session_state:
    st.session_state.file_name = None


# ── Helpers ───────────────────────────────────────────────────────────────────
def load_file(uploaded) -> pd.DataFrame:
    name = uploaded.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(uploaded)
    return pd.read_excel(uploaded)


def build_data_context(df: pd.DataFrame, max_rows: int = 50) -> str:
    """Return a compact text description of the dataframe for Gemini."""
    buf = io.StringIO()
    buf.write(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns\n\n")
    buf.write("Columns and dtypes:\n")
    for col, dtype in df.dtypes.items():
        buf.write(f"  {col}: {dtype}\n")
    buf.write("\nDescriptive statistics:\n")
    buf.write(df.describe(include="all").to_string())
    buf.write("\n\nSample data (first rows):\n")
    buf.write(df.head(max_rows).to_csv(index=False))
    return buf.getvalue()


def ask_gemini(question: str, data_context: str, history: list) -> str:
    """Stream a response from Gemini and return the full answer text."""
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    system = (
        "You are an expert data analyst. You are given information about a dataset "
        "and must answer the user's questions accurately and concisely. "
        "Use markdown for clarity when helpful (bullet points, bold, tables). "
        "If a calculation is needed, reason through it step-by-step."
    )

    # Build chat history: inject data context as the first exchange
    chat_history = [
        types.Content(role="user", parts=[types.Part(text=f"Here is the dataset context:\n\n{data_context}")]),
        types.Content(role="model", parts=[types.Part(text="Understood. I have the dataset context ready. Ask me anything about it.")]),
    ]

    # Append previous conversation turns (skip the most recent user message —
    # we'll send that via chat.send_message_stream)
    for msg in history[:-1]:
        role = "user" if msg["role"] == "user" else "model"
        chat_history.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))

    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(system_instruction=system),
        history=chat_history,
    )

    full_text = ""
    placeholder = st.empty()

    for chunk in chat.send_message_stream(question):
        if chunk.text:
            full_text += chunk.text
            placeholder.markdown(full_text + "▌")

    placeholder.markdown(full_text)
    return full_text


def auto_chart(df: pd.DataFrame):
    """Pick a sensible default chart for the dataset."""
    numeric_cols = df.select_dtypes("number").columns.tolist()
    cat_cols = df.select_dtypes(["object", "category"]).columns.tolist()

    # Detect date-like columns
    date_cols = []
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            date_cols.append(col)
        elif isinstance(col, str) and ("date" in col.lower() or "time" in col.lower()):
            try:
                pd.to_datetime(df[col], errors="raise")
                date_cols.append(col)
            except Exception:
                pass

    # Time-series line chart
    if date_cols and numeric_cols:
        dcol = date_cols[0]
        try:
            plot_df = df.copy()
            plot_df[dcol] = pd.to_datetime(plot_df[dcol])
            fig = px.line(
                plot_df.sort_values(dcol),
                x=dcol,
                y=numeric_cols[0],
                title=f"{numeric_cols[0]} over time",
            )
            return fig
        except Exception:
            pass

    # Bar chart: category vs numeric
    if cat_cols and numeric_cols:
        top_cats = df[cat_cols[0]].value_counts().head(20).index
        sub = df[df[cat_cols[0]].isin(top_cats)]
        agg = sub.groupby(cat_cols[0])[numeric_cols[0]].mean().reset_index()
        fig = px.bar(
            agg,
            x=cat_cols[0],
            y=numeric_cols[0],
            title=f"Average {numeric_cols[0]} by {cat_cols[0]}",
        )
        return fig

    # Histogram of first numeric column
    if numeric_cols:
        fig = px.histogram(
            df, x=numeric_cols[0], title=f"Distribution of {numeric_cols[0]}"
        )
        return fig

    return None


# ── Sidebar: file upload ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📁 Upload Dataset")
    uploaded = st.file_uploader(
        "CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        help="Supports .csv, .xlsx, .xls",
    )

    if uploaded and uploaded.name != st.session_state.file_name:
        with st.spinner("Loading data…"):
            try:
                df = load_file(uploaded)
                st.session_state.df = df
                st.session_state.file_name = uploaded.name
                st.session_state.messages = []
                st.success(f"Loaded **{uploaded.name}**")
            except Exception as e:
                st.error(f"Could not read file: {e}")

    st.divider()

    if st.session_state.df is not None:
        df = st.session_state.df
        st.markdown("### ℹ️ Dataset Info")
        st.markdown(
            f"""
            <div class="stat-card">
              <div class="stat-label">Rows</div>
              <div class="stat-value">{df.shape[0]:,}</div>
            </div>
            <div class="stat-card">
              <div class="stat-label">Columns</div>
              <div class="stat-value">{df.shape[1]}</div>
            </div>
            <div class="stat-card">
              <div class="stat-label">Missing values</div>
              <div class="stat-value">{df.isna().sum().sum():,}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()
        if st.button("🗑️ Clear chat history"):
            st.session_state.messages = []
            st.rerun()

# ── Guard: no file uploaded yet ───────────────────────────────────────────────
if st.session_state.df is None:
    st.info("👈  Upload a CSV or Excel file in the sidebar to get started.")
    st.stop()

df = st.session_state.df

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_overview, tab_chat = st.tabs(["📈 Overview", "💬 Ask Questions"])

# ── Tab 1: Overview ───────────────────────────────────────────────────────────
with tab_overview:
    st.markdown(f"### {st.session_state.file_name}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{df.shape[0]:,}")
    c2.metric("Columns", df.shape[1])
    c3.metric("Missing values", f"{df.isna().sum().sum():,}")
    pct = round((1 - df.isna().mean().mean()) * 100, 1)
    c4.metric("Completeness", f"{pct}%")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("#### 📋 Data Preview")
        st.dataframe(df.head(20), use_container_width=True, height=300)

    with right:
        st.markdown("#### 📊 Auto Chart")
        fig = auto_chart(df)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No suitable columns found for an automatic chart.")

    st.divider()
    st.markdown("#### 🔢 Descriptive Statistics")
    st.dataframe(df.describe(include="all").T, use_container_width=True)

    numeric_cols = df.select_dtypes("number").columns.tolist()
    if len(numeric_cols) >= 2:
        st.markdown("#### 🌡️ Correlation Heatmap")
        corr = df[numeric_cols].corr()
        fig_corr = px.imshow(
            corr,
            color_continuous_scale="RdBu_r",
            title="Correlation Matrix",
            zmin=-1,
            zmax=1,
            text_auto=".2f",
        )
        st.plotly_chart(fig_corr, use_container_width=True)

# ── Tab 2: Chat ───────────────────────────────────────────────────────────────
with tab_chat:
    st.markdown("#### 💬 Ask Anything About Your Data")
    st.caption(
        "Examples: *What are the top 5 values in column X?* · "
        "*Are there any outliers?* · *Summarize the key trends.*"
    )

    # Render previous messages
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.markdown(msg["content"])
        else:
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(msg["content"])

    # New question input
    question = st.chat_input("Ask a question about your data…")

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant", avatar="🤖"):
            try:
                data_ctx = build_data_context(df)
                answer = ask_gemini(question, data_ctx, st.session_state.messages)
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
            except KeyError:
                st.error(
                    "API key not found. Set the `GEMINI_API_KEY` environment variable."
                )
            except Exception as e:
                st.error(f"Error calling Gemini: {e}")
