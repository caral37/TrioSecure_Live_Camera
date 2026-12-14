# Database Design - TrioSecure (Unified)

TrioSecure uses a single unified database table to manage both user biometric profiles and authentication event data.

---

## Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    BIOMETRIC_SYSTEM {
        int user_id PK
        string username UNIQUE
        blob encoded_template "Encrypted + pixel-encoded biometric image"
        float match_score "Similarity score during login"
        string anomaly_score "Spoof/anomaly risk level"
        string auth_result "Success / Failed / Registered"
        text explanation_text "NLP explanation sentence"
        text security_flags "JSON report"
        string email "Notification address"
        timestamp last_login_time "System time"
    }
```

---

## Unified Table Definition: `biometric_system`

This single table handles all data flow requirements for the system (D1, D2, and D3 components in the DFD).

| Column | Type | Description |
| :--- | :--- | :--- |
| **user_id** | INT | **Primary Key**. Unique number for each user (Auto-increment). |
| **username** | VARCHAR(255) | **Unique**. Person's name / ID (Registration). |
| **encoded_template** | LONGBLOB | **Encrypted + pixel-encoded biometric image** (P2). |
| **match_score** | FLOAT | **Similarity score** calculated during login (P3). |
| **anomaly_score** | VARCHAR(50) | **Spoof/anomaly risk level** from LLM check (P4/P5). |
| **auth_result** | VARCHAR(50) | **Success / Failed / Registered** (P6). |
| **explanation_text** | TEXT | **NLP explanation sentence** (Explanation Generator). |
| **security_flags** | TEXT | Detailed JSON risk report from security analysis. |
| **email** | VARCHAR(255) | User's registered email for notifications. |
| **last_login_time** | TIMESTAMP | **Time of authentication** (System generated). |

---

## Data Management
- **Persistence**: Consolidated in `database.py`.
- **Logic**: Registration inserts a row with `encoded_template`. Login updates the same row (by `username`) with the latest `match_score`, `auth_result`, and `explanation_text`.
- **Audit**: This structure maintains the *latest* authentication state per user.
