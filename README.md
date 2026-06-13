# CardWise

> A polished credit-card recommender for Indian users, combining content-based matching, collaborative filtering, and hybrid score fusion.

CardWise analyzes spending habits, income, and lifestyle to surface credit cards that are more likely to deliver real value instead of generic perks.

## Features

- **Interactive Streamlit experience** - A multi-page UI that guides users from profile input to final recommendations.
- **FastAPI recommendation service** - A lightweight backend that exposes the ranking engine through a `/recommend` endpoint.
- **Hybrid scoring engine** - Blends content-based card matching with collaborative peer similarity for more balanced recommendations.
- **Value estimation** - Shows yearly reward income, perk value, and annual fee impact so results are easier to compare.
- **Recommendation breakdowns** - Surfaces top categories, match scores, and card-level context for each result.
- **Local data workflow** - Uses the bundled CSV files in `data/` and does not require an external database.

## Quick Start

### 1. Install dependencies

```bash
./venv/bin/python -m pip install -r requirements.txt
```

### 2. Run the API

```bash
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Run the Streamlit app

```bash
streamlit run app/streamlit_app.py
```

Open the UI at `http://localhost:8501`.

## What It Does

CardWise takes a simple user profile and monthly spending split, filters out cards that do not fit the eligibility rules, and scores the remaining cards from two angles:

- **Content fit** - Matches card features against the user's spending habits and financial profile.
- **Peer fit** - Looks at similar historical users to understand which cards performed well for them.
- **Hybrid ranking** - Blends both signals into one recommendation score so the final list feels grounded.
- **Value summary** - Returns readable card summaries with yearly reward potential, perk value, annual fee, and top spending categories.

## Project Layout

| Path | Purpose |
| --- | --- |
| `api/` | FastAPI service exposing `/recommend` |
| `app/` | Streamlit UI and page files |
| `data/` | Input CSV files for cards and users |
| `src/` | Recommendation engine modules |
| `requirements.txt` | Python dependencies |

## Data Files

The app reads from these local files:

- `data/cards.csv` - Card catalogue containing annual fees, reward rates, perk values, and eligibility rules.
- `data/users.csv` - Historical user profiles used to estimate collaborative similarity and peer-driven preferences.

## Requirements

- Python 3.9+
- A virtual environment is recommended

## Notes

- Keep the API running before using the Streamlit app.
- If you change code in `src/`, restart both the API and the UI.
- The app is designed to run locally with the bundled CSV data.

