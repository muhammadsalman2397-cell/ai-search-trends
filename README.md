# AI chatbot search interest on Google Trends

**Question:** How much do conclusions about AI tools depend on search wording and time period?

## Findings
1. With search terms, Claude ranks second (after ChatGPT) in 86 of 89 countries. With topics, Gemini ranks second in 84 of 89.
2. Across 87 countries (topics), ChatGPT's average share fell from 83.7% to 65.8% between the two yearly periods, while Gemini and Claude rose. Claude rose in all 87.
3. Five-year averages hide much of this recent change.

These are shares of search interest among four tools, not users or market share.

## Run it
    pip install -r requirements.txt
    jupyter notebook analysis.ipynb
    python build_dashboard.py

## Data
Source: Google Trends (all categories, web search). Files are in `data/`.
- `terms_*`: entries of type "Search term" (ChatGPT, Google Gemini, Claude, Microsoft Copilot)
- `topics_*`: ChatGPT (Topic), Gemini (Software), Claude (AI), Microsoft Copilot (Topic)
- `repeat_*`: second download of the yearly topic files

Download dates: _add the original and repeat dates here_.

Open `dashboard.html` in a browser. It lists the 85 countries with data in all three files it compares, so its second-place counts differ slightly from those above.
