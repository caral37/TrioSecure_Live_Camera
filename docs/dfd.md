# TrioSecure - Data Flow Diagram (DFD)

This document provides a detailed Data Flow Diagram (DFD) for the TrioSecure Biometric Authentication System, structured across Level 0, 1, and 2.

---

## Level 0: Context Diagram

Represents the entire system as a single process interacting with external entities.

```mermaid
graph TD
    User((User))
    Admin((Administrator))
    Sensor[Biometric Dataset/Sensor]
    System[0.0 TrioSecure Authentication System]

    User -- "Biometric Image" --> System
    System -- "Auth Result + Explanation" --> User
    Sensor -- "Raw Data" --> System
    Admin -- "System Management" --> System
```

---

## Level 1: Detailed DFD

Breaks the system into primary functional modules and shows data flow between them and data stores.

```mermaid
graph TD
    %% Entities
    User((User))

    %% Processes
    P1[P1 Biometric Acquisition]
    P2[P2 Pixel Encoding & Encryption]
    P3[P3 Encoded Feature Comparison]
    P4P5[P4/P5 LLM Adversarial Detection]
    P6[P6 Final Authentication Decision]

    %% Data Stores
    D1[(D1 Encrypted Template DB)]
    D2[(D2 Authentication Logs)]
    D3[(D3 LLM Knowledge Base)]

    %% Flow
    User -- "Biometric Image" --> P1
    P1 -- "Raw Image" --> P2
    P2 -- "Encoded Data" --> P3
    D1 -- "Templates" --> P3
    P3 -- "Comparison Result" --> P6
    
    P2 -- "Encoded Data" --> P4P5
    D3 -- "Adversarial Patterns" --> P4P5
    P4P5 -- "Security Check Result" --> P6
    
    P6 -- "Auth Result + Explanation" --> User
    P6 -- "Log Data" --> D2
```

---

## Level 2: Pixel Encoding & Verification Steps

Provides granular logic for handling encoding and verification steps.

```mermaid
graph TD
    %% Inputs
    Input[Raw Biometric Image]
    
    %% Data Stores
    D1[(D1 Encrypted Template DB)]
    D3[(D3 LLM Knowledge Base)]

    subgraph "Encoding & Verification Pipeline"
        S2122[2.1 & 2.2 Image Encryption & Pixel Transformation]
        S23[2.3 Encoded Feature Matching]
        S2425[2.4 & 2.5 LLM Anomaly Analysis & NLP Semantic Validation]
        S2627[2.6 & 2.7 Auth Decision & Natural Language Explanation]

        S2122 -- "Transformed Encoding" --> S23
        S23 -- "Match Metrics" --> S2425
        S2425 -- "Validation Status" --> S2627
    end

    Input --> S2122
    D1 -- "Stored Templates" --> S23
    D3 -- "Contextual Data" --> S2425
    S2627 -- "Result + Outcome" --> User((User))
```

---

## Process Descriptions

### Level 1 Processes
- **P1 Biometric Acquisition**: Receives the Biometric Image from the user.
- **P2 Pixel Encoding & Encryption**: Encodes the image and sends Encoded Data to the decision engine.
- **P3 Encoded Feature Comparison**: Compares the live data against templates in the Encrypted Template DB (**D1**).
- **P4/P5 LLM Adversarial Detection**: Uses the LLM Knowledge Base (**D3**) to check for spoofing or anomalies.
- **P6 Final Authentication Decision**: Takes inputs from comparison and security checks to log results in Authentication Logs (**D2**) and provide an outcome.

### Level 2 Specifics
- **Step 2.1 & 2.2**: Performs Image Encryption followed by Pixel Transformation.
- **Step 2.3**: Conducts Encoded Feature Matching against stored templates (**D1**).
- **Step 2.4 & 2.5**: Executes LLM Anomaly Analysis and NLP Semantic Validation to ensure the authenticity of the request via LLM Knowledge Base (**D3**).
- **Step 2.6 & 2.7**: Reaches an Authentication Decision and generates a Natural Language Explanation for the user.

---

## Data Stores
- **D1 Encrypted Template DB**: Stores the biometric profiles for registered users.
- **D2 Authentication Logs**: Stores the history of all login attempts and outcomes.
- **D3 LLM Knowledge Base**: Contains patterns for adversarial detection and semantic validation.

---

## How to Import into Draw.io
1. Open [draw.io](https://app.diagrams.net/).
2. Select **Arrange > Insert > Advanced > Mermaid**.
3. Copy/Paste the Mermaid code blocks.
4. Click **Insert**.
