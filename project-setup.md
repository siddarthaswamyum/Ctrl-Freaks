Behavioral Analytics Online Proctoring - Complete MVP
Quick Start (Copy-Paste Ready)
bash
# Clone and setup
git clone <your-repo>
cd BehavioralProctoringMVP

# Backend
cd backend
pip install -r requirements.txt
python app.py
  
Note: To avoid editor/language-server (Pylance) errors for imports like "scikit-learn" or "joblib", create and activate a Python virtual environment and install the dependencies before opening your editor:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

# Frontend (new terminal)
cd frontend
npm install
npm start

# Access at http://localhost:3000
Project Structure
text
BehavioralProctoringMVP/
├── backend/
│   ├── app.py                    # FastAPI main server
│   ├── feature_extraction.py     # Feature computation
│   ├── ml_models.py              # Anomaly detection + risk scoring
│   ├── baseline_profile.py       # User baseline learning
│   ├── intervention.py           # Decision logic
│   ├── storage.py                # Database functions
│   ├── db_models.py              # ORM models
│   ├── requirements.txt          # Dependencies
│   └── tests/
│       ├── test_features.py
│       ├── test_ml.py
│       └── test_intervention.py
│
├── frontend/
│   ├── src/
│   │   ├── index.html            # Main exam page
│   │   ├── app.js                # Event listeners
│   │   ├── mouseListener.js      # Mouse tracking
│   │   ├── keyboardListener.js   # Keystroke tracking
│   │   ├── windowListener.js     # Tab switching
│   │   ├── dashboard.js          # Live risk visualization
│   │   └── styles.css            # Styling
│   ├── package.json
│   └── webpack.config.js
│
├── docker-compose.yml            # PostgreSQL + Redis
├── README.md
└── .env
Files Included
✅ Complete backend with FastAPI

✅ Frontend with real-time event capture

✅ ML model (Isolation Forest)

✅ Live dashboard with WebSocket

✅ Database schema + migrations

✅ Unit tests

✅ Docker configuration

✅ GDPR compliance logging

Key Features
Real-time mouse + keyboard + window tracking

Adaptive baseline profiling

Anomaly detection (Isolation Forest)

Live risk scoring (0-100)

Intervention triggers (Warning/Flag/Block)

GDPR audit logging

Responsive dashboard

Deployment ready