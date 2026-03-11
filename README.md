# 🐇 Talking Rabbitt — Conversational Data Intelligence

> **Data should be a conversation, not a chore.**

Talking Rabbitt is a conversational AI layer that sits on top of your enterprise data, allowing you to "talk" to your business in real-time. Upload any CSV, ask questions in plain English, and get instant answers with beautiful auto-generated visualizations.

## ✨ Features

- **📤 CSV/Excel Upload** — Drag and drop any structured data file
- **💬 Natural Language Queries** — Ask questions in plain English, powered by Google Gemini LLM
- **📊 Auto-Visualization** — Charts (bar, line, pie, scatter) generated automatically from your questions
- **💡 Smart Suggestions** — AI-generated question suggestions based on your dataset
- **📋 Data Quality Report** — Instant assessment of completeness, missing values, duplicates
- **🧠 Conversation Memory** — Follow-up questions with context from previous queries
- **🎨 Premium Dark UI** — Polished, branded interface with glassmorphism design
- **🔄 Local Fallback** — Works without API key with basic pattern-matching analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Google Gemini API key (free at [ai.google.dev](https://ai.google.dev)) — optional but recommended

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/talking-rabbitt.git
cd talking-rabbitt

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

### Usage

1. Open `http://localhost:8501` in your browser
2. Enter your Gemini API key in the sidebar (optional)
3. Upload a CSV file or check "Use sample sales data"
4. Start asking questions!

### Example Questions
- *"Which region had the highest revenue?"*
- *"Show me the trend of revenue over time"*
- *"What's the average profit by product category?"*
- *"Compare units sold across all regions"*
- *"Give me a summary of the key insights"*

## 📁 Project Structure

```
talking-rabbitt/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── sample_data.csv         # Sample sales dataset for demo
├── .streamlit/
│   └── config.toml         # UI theme configuration
├── docs/
│   ├── market-research.md  # Competitor benchmarking & kill strategy
│   ├── icp-pmf.md          # ICP & product-market fit analysis
│   ├── custom-proposal.md  # Executive proposal for Meesho
│   └── feature-roadmap.md  # Feature recommendations (RICE scored)
└── README.md
```

## 🏗️ Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| AI/LLM | Google Gemini 2.0 Flash |
| Data Processing | Pandas |
| Visualization | Plotly |
| Language | Python 3.9+ |

## 📊 Sample Data

The included `sample_data.csv` contains realistic sales data with:
- **52 records** across Q1 2025
- **Columns**: Date, Region, Product, Category, Units_Sold, Revenue, Cost, Profit
- **4 Regions**: North, South, East, West
- **6 Products**: Laptop Pro, SmartWatch X, Running Shoes, Organic Tea, Cotton T-Shirt, Protein Bar
- **4 Categories**: Electronics, Footwear, Food & Beverage, Apparel

## 🔐 Privacy & Security

- Your data is processed locally on your machine
- Only column names and data types are sent to the LLM (not actual data rows)
- API keys are stored in session only — never persisted
- No data is stored on external servers

## 📄 Strategy Documents

This repository includes comprehensive strategy documents:

1. **[Market Research](docs/market-research.md)** — Benchmarking Darwinbox, HROne, ThoughtSpot, Tableau, PowerBI
2. **[ICP & PMF Analysis](docs/icp-pmf.md)** — Ideal Customer Profile, buyer personas, objection handling
3. **[Custom Proposal](docs/custom-proposal.md)** — Executive proposal for Meesho
4. **[Feature Roadmap](docs/feature-roadmap.md)** — 3 RICE-scored features, phased roadmap, MoSCoW

---

Built for the **Rabbit AI Product Manager Challenge** 🐇
