# AI Data Analyst

A web-based data analysis application powered by Google Gemini AI. Upload a CSV or Excel file, explore automatic visualizations, and ask natural language questions about your data — no SQL or coding required.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-red) ![Gemini](https://img.shields.io/badge/Gemini-2.5--flash-orange)

---

## Features

- **Natural Language Q&A** — Ask questions about your data in plain English and get expert-level responses from Gemini AI
- **Automatic Visualizations** — Intelligent chart generation (time-series, bar charts, histograms, correlation heatmaps) based on your data's structure
- **Multi-format Support** — Upload CSV, XLSX, and XLS files
- **Conversational Memory** — Multi-turn chat that retains context across the session
- **Dataset Overview** — Instant summary of rows, columns, data types, missing values, and descriptive statistics
- **Streaming Responses** — Live output as the AI generates its answer
- **Zero-code Interface** — Fully browser-based, no programming knowledge needed

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| UI Framework | [Streamlit](https://streamlit.io/) |
| AI Model | Google Gemini 2.5 Flash (`google-genai`) |
| Data Processing | Pandas |
| Visualizations | Plotly |
| Excel Support | openpyxl |
| Language | Python 3.9+ |

---

## Installation

### 1. Clone the repository

```bash
git clone <repo-url>
cd ai-data-analyst
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your Gemini API key

Get a free API key from [Google AI Studio](https://aistudio.google.com/).

```bash
# macOS/Linux
export GEMINI_API_KEY="your_api_key_here"

# Windows (Command Prompt)
set GEMINI_API_KEY=your_api_key_here

# Windows (PowerShell)
$env:GEMINI_API_KEY="your_api_key_here"
```

### 5. Run the app

```bash
streamlit run app.py
```

The app opens automatically at `http://localhost:8501`.

---

## How to Use

1. **Upload a file** — Use the sidebar to upload a CSV or Excel file
2. **Explore the Overview tab** — Review dataset stats, data preview, auto-generated charts, and a correlation heatmap
3. **Switch to the Chat tab** — Ask questions about your data in the chat box
4. **Iterate** — Follow up with more questions; the AI remembers prior conversation context

---

## Business Use Cases

### Sales & Revenue Analysis
Upload a sales export and ask: *"Which product categories drove the most revenue last quarter?"* or *"Show me the top 10 customers by order value."*

### HR & Workforce Reporting
Analyze headcount, attrition, or compensation data: *"What is the average tenure by department?"* or *"Which roles have the highest turnover rate?"*

### Financial Operations
Load a transaction ledger or expense report: *"What are the largest cost centers this year?"* or *"Identify any months where spending exceeded budget."*

### Marketing Campaign Performance
Examine campaign metrics: *"Which channels had the best conversion rate?"* or *"How did click-through rates change week over week?"*

### Supply Chain & Inventory
Explore inventory or logistics data: *"Which SKUs have been out of stock the longest?"* or *"What is the average lead time by supplier?"*

### Customer Support Analytics
Analyze ticket data: *"What are the most common issue categories?"* or *"Which support agents resolve tickets the fastest?"*

---

## Project Structure

```
ai-data-analyst/
├── app.py              # Main application (UI + AI logic)
├── check_models.py     # Utility to list available Gemini models
├── requirements.txt    # Python dependencies
└── README.md
```

---

## Requirements

```
streamlit>=1.40.0
google-genai
pandas>=2.0.0
openpyxl>=3.1.0
plotly>=5.20.0
```

---

## Troubleshooting

**`GEMINI_API_KEY not set` error** — Ensure the environment variable is exported in the same terminal session where you run `streamlit run app.py`.

**File upload errors** — Verify the file is a valid CSV or Excel format and is not password-protected.

**Model not found** — Run `python check_models.py` to list the Gemini models available to your API key.

---

## License

MIT
