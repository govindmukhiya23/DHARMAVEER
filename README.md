# 🛡️ SentinelGuard

<div align="center">

![SentinelGuard Logo](https://img.shields.io/badge/SentinelGuard-AI%20Powered-blue?style=for-the-badge&logo=shield)

**AI-Powered Multi-Modal Disinformation Monitoring & Verification Platform**

[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)](https://python.org)
[![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react)](https://reactjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![Supabase](https://img.shields.io/badge/Supabase-Database-3ECF8E?style=flat-square&logo=supabase)](https://supabase.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

[Demo](#demo) • [Features](#features) • [Installation](#installation) • [Architecture](#architecture) • [API](#api-documentation) • [Contributing](#contributing)

</div>

---

## 📋 Overview

SentinelGuard is an enterprise-grade AI platform that continuously monitors public internet sources and user-submitted content to detect, classify, and track disinformation. Using multi-modal artificial intelligence across **text, images, audio, and video**, SentinelGuard:

- ✅ Labels content as **Fake** or **Real** with confidence scores
- ✅ Provides **explainable AI** output for transparency
- ✅ Traces **campaign origins** and propagation
- ✅ Generates **real-time alerts** for officers
- ✅ Offers **role-based dashboards** for different user types

---

## 🎯 Problem Statement

Disinformation campaigns are increasingly used to manipulate public perception and disrupt operations. Existing systems:
- Focus primarily on text-based detection
- Lack explainability and transparency
- Cannot perform real-time monitoring at scale
- Don't trace campaign origins

**SentinelGuard solves these challenges with a comprehensive, multi-modal AI approach.**

---

## ✨ Features

### Core Capabilities

| Feature | Description |
|---------|-------------|
| 🔍 **Multi-Modal Analysis** | Analyze text, images, audio, and video |
| ⚡ **Real-Time Detection** | Results in under 3 seconds |
| 🧠 **Explainable AI** | Understand why content is flagged |
| 📊 **Campaign Tracking** | Trace disinformation to its source |
| 🔔 **Alert System** | Real-time notifications for officers |
| 👥 **Role-Based Access** | Public, Officer, and Admin dashboards |

### User Roles

| Role | Access |
|------|--------|
| **Normal User** | View verified fake/real posts |
| **Officer** | Analyze content, manage alerts, track campaigns |
| **Admin** | Full system control and user management |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Web Client                            │
│                    (React + Tailwind)                        │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    FastAPI Backend                           │
│         (Authentication, API Routes, Business Logic)         │
└─────────────────────────┬───────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
┌─────────────────┐ ┌─────────────┐ ┌─────────────────┐
│   AI Services   │ │  Supabase   │ │  Notification   │
│ (OpenAI/Gemini) │ │  Database   │ │    Service      │
└─────────────────┘ └─────────────┘ └─────────────────┘
```

### Fusion Engine Formula

```
Final Score = 0.4(Text) + 0.3(Image) + 0.2(Audio) + 0.1(Video)
```

---

## 🛠️ Tech Stack

### Frontend
- **React 18** - UI Framework
- **Tailwind CSS** - Styling
- **React Router** - Navigation
- **Zustand** - State Management
- **React Query** - Data Fetching
- **Recharts** - Visualizations

### Backend
- **FastAPI** - Python Web Framework
- **Python 3.11+** - Runtime
- **Pydantic** - Data Validation
- **JWT** - Authentication

### AI/ML
- **OpenAI API** - Text Analysis
- **Google Gemini** - Multi-Modal Analysis
- **PyTorch** - Custom Models

### Database
- **Supabase** (PostgreSQL) - Primary Database
- **Row Level Security** - Data Protection

### DevOps
- **Docker** - Containerization
- **WebSockets** - Real-time Updates

---

## 🚀 Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm or yarn
- Supabase account

### Backend Setup

```bash
# Navigate to backend
cd SentinelGuard/backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run the server
python main.py
```

### Frontend Setup

```bash
# Navigate to frontend
cd SentinelGuard/frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Database Setup

1. Create a Supabase project at [supabase.com](https://supabase.com)
2. Run `database/schema.sql` in SQL Editor
3. (Optional) Run `database/seed.sql` for demo data
4. Update `.env` with Supabase credentials

---

## 📡 API Documentation

### Base URL
```
http://localhost:8000
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/login` | User authentication |
| `POST` | `/auth/register` | User registration |
| `GET` | `/auth/me` | Get current user |
| `POST` | `/analyze/text` | Analyze text content |
| `POST` | `/analyze/image` | Analyze image |
| `POST` | `/analyze/multimodal` | Multi-modal analysis |
| `GET` | `/posts/verified` | Get verified posts |
| `GET` | `/posts/fake` | Get fake posts |
| `GET` | `/posts/real` | Get real posts |
| `GET` | `/alerts` | Get alerts (Officer) |
| `PATCH` | `/alerts/{id}` | Update alert |
| `GET` | `/campaigns` | Get campaigns (Officer) |
| `GET` | `/campaigns/{id}/graph` | Get propagation graph |

### Example Request

```bash
curl -X POST "http://localhost:8000/analyze/text" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"content": "Text to analyze for disinformation"}'
```

### Example Response

```json
{
  "id": "analysis_123",
  "final_verdict": "FAKE",
  "final_score": 0.87,
  "modality_results": [
    {
      "modality": "text",
      "is_fake": true,
      "confidence": 0.87,
      "explanation": "Multiple disinformation indicators detected"
    }
  ],
  "severity": "high",
  "processing_time_ms": 1250
}
```

---

## 📊 Success Metrics

| Metric | Target | Status |
|--------|--------|--------|
| Detection Accuracy | ≥95% | 🎯 |
| False Positive Rate | ≤2% | 🎯 |
| Response Time | <3 sec | ✅ |
| System Uptime | ≥99% | ✅ |

---

## 🗺️ Roadmap

### Phase 1 (MVP) ✅
- [x] Text & image detection
- [x] Verified posts feed
- [x] Authentication system
- [x] Basic dashboards

### Phase 2 🚧
- [ ] Autonomous internet monitoring
- [ ] Real-time alerts
- [ ] Campaign tracking
- [ ] WebSocket notifications

### Phase 3 📋
- [ ] Audio analysis
- [ ] Video deepfake detection
- [ ] Advanced analytics
- [ ] Mobile app

### Future Enhancements 🔮
- Blockchain evidence ledger
- Edge AI deployment
- Multi-language support
- API marketplace

---

## 📁 Project Structure

```
SentinelGuard/
├── backend/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Configuration
│   ├── requirements.txt     # Python dependencies
│   ├── routers/
│   │   ├── auth.py          # Authentication routes
│   │   ├── posts.py         # Posts routes
│   │   ├── analysis.py      # Analysis routes
│   │   ├── alerts.py        # Alerts routes
│   │   └── campaigns.py     # Campaigns routes
│   └── services/
│       ├── ai_analyzer.py   # AI analysis engine
│       └── database.py      # Database service
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main app component
│   │   ├── pages/           # Page components
│   │   ├── layouts/         # Layout components
│   │   ├── store/           # State management
│   │   └── services/        # API services
│   ├── package.json
│   └── tailwind.config.js
├── database/
│   ├── schema.sql           # Database schema
│   ├── seed.sql             # Demo data
│   └── README.md            # Setup instructions
└── README.md                # This file
```

---

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting PRs.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Govind Mukhiya**
- B.Tech CSE (AI & ML)
- GitHub: [@govindmukhiya](https://github.com/govindmukhiya)

---

## 🙏 Acknowledgments

- OpenAI for GPT API
- Google for Gemini API
- Supabase for database infrastructure
- The open-source community

---

<div align="center">

**Built with ❤️ for truth in the digital age**

[⬆ Back to Top](#-sentinelguard)

</div>
