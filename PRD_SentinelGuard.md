# 📘 Product Requirements Document (PRD)

## Product Name

**SentinelGuard** – AI-Powered Multi-Modal Disinformation Monitoring & Verification Platform

## Version

1.0

## Author

Govind Mukhiya – B.Tech CSE (AI & ML)

## Date

February 2026

## Platform

Web Application (Primary) + Mobile App (Future Extension)

---

# 1. Executive Summary

SentinelGuard is an AI-powered web platform that continuously monitors public internet sources and user-submitted content to detect, classify, and track disinformation. Using multi-modal artificial intelligence across text, images, audio, and video, SentinelGuard labels content as **Fake or Real**, provides confidence scores and explanations, traces campaign origins, and generates real-time alerts for officers.

The platform includes **role-based dashboards**: a public transparency dashboard for normal users and an operational dashboard for officers.

---

# 2. Problem Statement

Disinformation campaigns are increasingly used to manipulate public perception and disrupt operations. Existing systems primarily focus on text-based detection and lack explainability, real-time monitoring, and campaign tracing.

Manual monitoring is not scalable and cannot keep up with the speed of modern information warfare.

---

# 3. Goals & Objectives

### Primary Objectives

- Detect disinformation with ≥95% accuracy
- Provide classification within ≤3 seconds
- Operate autonomously 24/7

### Secondary Objectives

- Show verified Fake vs Real posts
- Trace origin and propagation
- Provide explainable AI output

---

# 4. Target Users

- Normal Users (public viewers)
- Officers / Analysts
- Administrators

---

# 5. User Roles & Permissions

| Role        | Access                            |
| ----------- | --------------------------------- |
| Normal User | View verified posts               |
| Officer     | Analyze, view alerts, take action |
| Admin       | Full system control               |

---

# 6. Core Features

- Autonomous internet monitoring
- Multi-modal AI analysis
- Public verification feed
- Officer alert system
- Campaign tracking
- Role-based dashboards

---

# 7. Functional Requirements

## 7.1 Content Ingestion

- Auto collection from internet
- Manual upload

## 7.2 AI Analysis

- Text detection
- Image detection
- Audio (future)
- Video (future)

## 7.3 Fusion Engine

```
Final Score = 0.4(Text) + 0.3(Image) + 0.2(Audio) + 0.1(Video)
```

---

## 7.4 Verification Feed

- Fake posts list
- Real posts list
- Confidence score
- Explanation

---

## 7.5 Alerts (Officer)

- Real-time alerts
- Severity levels
- Alert history

---

## 7.6 Campaign Tracking

- Propagation graph
- Ground-zero source

---

# 8. Non-Functional Requirements

- Response time <3 seconds
- Uptime ≥99%
- Secure authentication
- Scalable architecture

---

# 9. System Architecture

```
┌─────────────────┐
│   Web Client    │
└────────┬────────┘
         │
┌────────▼────────┐
│ Frontend (React)│
└────────┬────────┘
         │
┌────────▼────────┐
│ FastAPI Backend │
└────────┬────────┘
         │
┌────────▼────────┐
│ AI Models / APIs│
└────────┬────────┘
         │
┌────────▼────────┐
│Supabase Database│
└────────┬────────┘
         │
┌────────▼────────┐
│Notification Svc │
└─────────────────┘
```

---

# 10. Technology Stack

### Frontend

- React
- Tailwind CSS

### Backend

- FastAPI
- Python

### AI/ML

- OpenAI API
- Gemini API
- PyTorch

### Database

- Supabase

### Notifications

- WebSockets / Firebase

---

# 11. Database Entities

```sql
-- Core Tables
users              -- User accounts and roles
posts              -- Ingested content
analysis_results   -- AI analysis outputs
verified_posts     -- Final verified content
alerts             -- Officer notifications
campaigns          -- Tracked disinformation campaigns
```

---

# 12. API Endpoints (High Level)

| Method | Endpoint           | Description              |
| ------ | ------------------ | ------------------------ |
| POST   | `/auth/login`      | User authentication      |
| POST   | `/analyze`         | Submit content for analysis |
| GET    | `/verified-posts`  | Get verified posts feed  |
| GET    | `/alerts`          | Get officer alerts       |
| GET    | `/campaigns/{id}`  | Get campaign details     |

---

# 13. UI Pages

### Normal User

- Home
- Fake Posts
- Real Posts
- Post Details

### Officer

- Dashboard
- Alerts
- Analyze Content
- Campaign View

### Admin

- User Management
- System Settings

---

# 14. MVP Scope

### Phase 1 (MVP)

- [x] Text & image detection
- [x] Verified feed
- [x] Login system

### Phase 2

- [ ] Auto monitoring
- [ ] Alerts
- [ ] Campaign tracking

### Phase 3

- [ ] Audio & video analysis
- [ ] Advanced analytics

---

# 15. Success Metrics

| Metric              | Target    |
| ------------------- | --------- |
| Detection Accuracy  | ≥95%      |
| False Positive Rate | ≤2%       |
| Alert Latency       | ≤3 sec    |
| System Uptime       | ≥99%      |

---

# 16. Risks & Mitigation

| Risk              | Impact | Mitigation                          |
| ----------------- | ------ | ----------------------------------- |
| Dataset bias      | High   | Diverse training data, regular audits |
| API dependency    | Medium | Fallback models, caching            |
| False alarms      | Medium | Human-in-loop review, threshold tuning |

---

# 17. Future Enhancements

- 🔗 **Blockchain Evidence Ledger** – Immutable audit trail
- 🖥️ **Edge AI Deployment** – Low-latency local inference
- 📱 **Mobile App** – iOS/Android companion app
- 🌐 **Multi-language Support** – Detect disinformation in multiple languages

---

# 18. Conclusion

SentinelGuard delivers a scalable, explainable, and automated AI solution for real-time disinformation monitoring and verification. It empowers both public users and officers with transparent, AI-driven insights to combat modern information warfare.

---

## 📎 Appendix

### A. Glossary

| Term | Definition |
| ---- | ---------- |
| Disinformation | False information spread deliberately to deceive |
| Multi-modal AI | AI that processes multiple data types (text, image, audio, video) |
| Fusion Engine | System that combines multiple AI outputs into a single score |

### B. References

- OpenAI API Documentation
- Google Gemini API Documentation
- Supabase Documentation
- FastAPI Documentation

---

**© 2026 Govind Mukhiya | SentinelGuard Project**
