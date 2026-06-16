# Football Prediction Platform

A full-stack machine learning application for predicting football (soccer) match outcomes using historical World Cup data and XGBoost classification.

## Architecture

**Backend**: FastAPI server with XGBoost model for prediction  
**Frontend**: React 19 with TypeScript, Vite bundler, Tailwind CSS v4 styling, and RxJS state management

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **ML**: XGBoost 3.x, scikit-learn, pandas, numpy
- **Data**: World Cup dataset from [openfootball/world-cup](https://github.com/openfootball/world-cup)
- **Testing**: pytest with pytest-cov
- **Package Manager**: uv

### Frontend
- **Framework**: React 19 with TypeScript 5.7+
- **Build**: Vite 8.x
- **Styling**: Tailwind CSS v4 (@tailwindcss/vite)
- **State**: RxJS 7.8.2 BehaviorSubject
- **Icons**: lucide-react 1.20.0
- **Testing**: vitest with @testing-library/react
- **Package Manager**: pnpm

## Quick Start

### Backend

1. **Install dependencies**:
   ```powershell
   cd backend
   uv sync
   ```

2. **Import World Cup data**:
   ```powershell
   python .\scripts\import_worldcup.py --source-dir .\data\worldcup_raw --output .\data\worldcup_matches.csv
   ```

3. **Train model**:
   ```powershell
   uv run python -c "from core.model.train import train_xgboost_classifier; from core.data.io import read_matches_csv; matches = read_matches_csv('data/worldcup_matches.csv'); train_xgboost_classifier(matches)"
   ```

4. **Run server**:
   ```powershell
   uv run -m core
   ```
   Server runs on `http://localhost:8000`

5. **Run tests**:
   ```powershell
   uv run test
   ```

### Frontend

1. **Install dependencies**:
   ```powershell
   cd frontend
   pnpm install
   ```

2. **Development server**:
   ```powershell
   pnpm dev
   ```
   App runs on `http://localhost:5173`

3. **Run tests**:
   ```powershell
   pnpm test:run
   ```

4. **Build**:
   ```powershell
   pnpm build
   ```

5. **Lint**:
   ```powershell
   pnpm lint
   ```

## API Endpoints

### GET /health
Health check endpoint
```
Response: { "status": "Ok" }
```

### POST /predict
Predict match outcome probabilities
```json
Request:
{
  "home_team": "Brazil",
  "away_team": "Argentina",
  "league": "World Cup",
  "season": 2026,
  "date": "2026-06-01",
  "home_odds": 1.5,
  "draw_odds": 3.2,
  "away_odds": 5.0
}

Response:
{
  "home_win_prob": 0.45,
  "draw_prob": 0.28,
  "away_win_prob": 0.27,
  "model_version": "2026-06-16T12:34:56"
}
```

## Project Structure

```
backend/
├── src/core/
│   ├── data/              # Data loading, parsing, validation
│   ├── features/          # Feature engineering (Elo, form, odds)
│   ├── model/             # XGBoost training, metrics, artifact management
│   ├── api/               # FastAPI app and routes
│   └── __main__.py        # Server entry point
├── scripts/
│   └── import_worldcup.py # World Cup CSV importer
├── data/                  # CSV files and raw data
└── models/                # Trained model artifacts

frontend/
├── src/
│   ├── api/               # HTTP client for backend
│   ├── state/             # RxJS BehaviorSubject stores
│   ├── pages/             # Dashboard page component
│   └── test/              # Test setup
├── vite.config.ts         # Vite + Vitest config
└── tsconfig.json          # TypeScript config
```

## Features

- **Historical Data**: 1,108 World Cup matches with match results and bookmaker odds
- **Feature Engineering**: 
  - Elo ratings for team strength
  - Rolling 5-match form statistics
  - Implied probabilities from odds
- **Model**: XGBoost multiclass classifier (Home/Draw/Away)
- **Predictions**: Real-time match outcome probabilities via REST API
- **Dashboard**: Interactive React UI with prediction form and probability visualizer
- **CORS**: Configured for local development (localhost:5173, localhost:3000)

## Development

### Adding Features
1. Backend: Update schema → implement feature → add tests
2. Frontend: Update API client → add React component → add tests
3. Both: Run test suites before committing

### Training New Models
Replace `data/worldcup_matches.csv` and rerun the training command. Model artifacts are persisted to `backend/models/`.

## Status

- ✅ Data layer with validation
- ✅ Feature engineering (Elo, form, odds)
- ✅ XGBoost model training
- ✅ FastAPI prediction endpoint
- ✅ React dashboard UI
- ✅ Full test coverage (17 backend, 4 frontend)

## Next Steps

- [ ] Stage 7: Prediction logging and metrics endpoint
- [ ] Stage 8: Model retraining CLI
- [ ] Production deployment configuration
