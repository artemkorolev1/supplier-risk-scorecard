# Scorecard Ingestion and Report Mapping Diagram

This document contains a comprehensive visual and structural map showing how the raw data collected from different external sources is processed, normalized, and mapped to specific fields and categories in the final **Supplier External Risk Scorecard Report**.

## Connection Diagram

The Mermaid diagram below visualizes the flow of data from raw API collection inputs down to the final report sections:

```mermaid
graph TD
    %% Define styles
    classDef source fill:#e1f5fe,stroke:#01579b,stroke-width:2px;
    classDef process fill:#f3e5f5,stroke:#4a148c,stroke-width:2px;
    classDef category fill:#fff3e0,stroke:#e65100,stroke-width:2px;
    classDef field fill:#efebe9,stroke:#3e2723,stroke-width:1px;

    %% Data Source Nodes
    subgraph Data_Collectors["1. Data Collectors (Phase 1)"]
        USASP["USAspending Collector"]:::source
        SEC["SEC EDGAR Collector"]:::source
        GNEWS["Google News Collector"]:::source
    end

    %% Central processing
    subgraph Ingestion_Pipeline["2. Ingestion & Normalization"]
        PIPE["Central Pipeline (pipeline.py)"]:::process
        MODELS["Unified Data Models (models.py)"]:::process
        USASP --> PIPE
        SEC --> PIPE
        GNEWS --> PIPE
        PIPE --> MODELS
    end

    %% Final Scorecard Report Categories
    subgraph Scorecard_Categories["3. Scorecard Report Categories & Fields"]
        
        %% Quality Category
        subgraph Quality["Quality (20% Weight)"]:::category
            Q1["Recall Events"]:::field
            Q2["Quality Sentiment"]:::field
            Q3["10-K Quality Concerns"]:::field
            Q4["ISO Certifications"]:::field
        end

        %% Compliance Category
        subgraph Compliance["Compliance (15% Weight)"]:::category
            C1["Contract Adherence"]:::field
            C2["Regulatory / Legal"]:::field
            C3["Sanctions Check"]:::field
            C4["ESG Signals"]:::field
        end

        %% Responsiveness Category
        subgraph Responsiveness["Responsiveness (15% Weight)"]:::category
            R1["News Sentiment"]:::field
            R2["Dispute / Lawsuit Signal"]:::field
        end

        %% Strategic Value Category
        subgraph StrategicValue["Strategic Value (15% Weight)"]:::category
            S1["Revenue"]:::field
            S2["Employees"]:::field
            S3["Federal Contract Value"]:::field
            S4["R&D / Innovation Signal"]:::field
        end

        %% Cost Category
        subgraph Cost["Cost (15% Weight)"]:::category
            CO1["Federal Price Compliance"]:::field
        end
    end

    %% Connector Lines
    MODELS --> Q1 & Q2 & Q3 & Q4
    MODELS --> C1 & C2 & C3 & C4
    MODELS --> R1 & R2
    MODELS --> S1 & S2 & S3 & S4
    MODELS --> CO1

    %% Specific Collector to Field Mappings
    USASP -.->|wires to| C1
    USASP -.->|wires to| S3
    USASP -.->|wires to| CO1

    SEC -.->|wires to| Q1
    SEC -.->|wires to| Q3
    SEC -.->|wires to| C2
    SEC -.->|wires to| R2
    SEC -.->|wires to| S1
    SEC -.->|wires to| S2
    SEC -.->|wires to| S4

    GNEWS -.->|wires to| Q1
    GNEWS -.->|wires to| Q2
    GNEWS -.->|wires to| Q4
    GNEWS -.->|wires to| C2
    GNEWS -.->|wires to| C3
    GNEWS -.->|wires to| C4
    GNEWS -.->|wires to| R1
    GNEWS -.->|wires to| R2
```

## Field Connection Breakdown

### 1. USAspending.gov
* **Federal Contract Value** $\rightarrow$ Placed under **Strategic Value**. Measures the total volume of federal obligations awarded to the supplier.
* **Federal Price Compliance** $\rightarrow$ Placed under **Cost**. Assesses pricing metrics and contract values against federal averages.
* **Contract Adherence** $\rightarrow$ Placed under **Compliance**. Tracks historical past performance and completion status on federal contracts.

### 2. SEC EDGAR (Full-Text Search)
* **Revenue** $\rightarrow$ Placed under **Strategic Value**. Extracted from standard 10-K financial disclosures.
* **Employees** $\rightarrow$ Placed under **Strategic Value**. Extracted from 10-K Item 1 (where available) to gauge corporate size.
* **R&D / Innovation Signal** $\rightarrow$ Placed under **Strategic Value**. Analyzes research & development expenditures.
* **Regulatory / Legal** & **Dispute / Lawsuit Signal** $\rightarrow$ Placed under **Compliance** / **Responsiveness**. Extracted from Item 3 (Legal Proceedings).
* **Recall Events** & **10-K Quality Concerns** $\rightarrow$ Placed under **Quality**. Extracted from Item 1A (Risk Factors).

### 3. Google News RSS
* **News Sentiment** $\rightarrow$ Placed under **Responsiveness**. Analyzes sentiment of recent articles about the supplier.
* **Quality Sentiment** $\rightarrow$ Placed under **Quality**. Analyzes keyword-filtered news for mentions of product/service quality.
* **Recall Events** $\rightarrow$ Placed under **Quality**. Scans for product recalls or major failures.
* **ISO Certifications** $\rightarrow$ Placed under **Quality**. Detects news announcements of new certifications.
* **Sanctions Check** & **ESG Signals** $\rightarrow$ Placed under **Compliance**. Flags mentions of regulatory sanctions or environmental/social incidents.
