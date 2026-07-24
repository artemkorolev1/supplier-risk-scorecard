---
excalidraw-plugin: parsed
tags: [excalidraw]
---
==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠==

# Excalidraw Data

## Text Elements
%%
## Drawing
```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "hermes-agent",
  "elements": [
    {
      "type": "text",
      "id": "title",
      "x": 200,
      "y": 10,
      "text": "Supplier External Risk Scorecard \u2014 Data Mapping Flow",
      "fontSize": 24,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "originalText": "Supplier External Risk Scorecard \u2014 Data Mapping Flow",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "src_usasp",
      "x": 50,
      "y": 150,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#e1f5fe",
      "fillStyle": "solid",
      "strokeColor": "#01579b",
      "boundElements": [
        {
          "id": "t_src_usasp",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_src_usasp",
      "x": 55,
      "y": 155,
      "width": 170,
      "height": 70,
      "text": "USAspending Collector\n- Obligations\n- Contract values",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "src_usasp",
      "originalText": "USAspending Collector\n- Obligations\n- Contract values",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "src_sec",
      "x": 50,
      "y": 290,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#e1f5fe",
      "fillStyle": "solid",
      "strokeColor": "#01579b",
      "boundElements": [
        {
          "id": "t_src_sec",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_src_sec",
      "x": 55,
      "y": 295,
      "width": 170,
      "height": 70,
      "text": "SEC EDGAR Collector\n- 10-K filings\n- Risk & Legal reports",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "src_sec",
      "originalText": "SEC EDGAR Collector\n- 10-K filings\n- Risk & Legal reports",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "src_gnews",
      "x": 50,
      "y": 430,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#e1f5fe",
      "fillStyle": "solid",
      "strokeColor": "#01579b",
      "boundElements": [
        {
          "id": "t_src_gnews",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_src_gnews",
      "x": 55,
      "y": 435,
      "width": 170,
      "height": 70,
      "text": "Google News Collector\n- Sentiment analysis\n- Recall & Event news",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "src_gnews",
      "originalText": "Google News Collector\n- Sentiment analysis\n- Recall & Event news",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "ingest_pipe",
      "x": 290,
      "y": 290,
      "width": 190,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#f3e5f5",
      "fillStyle": "solid",
      "strokeColor": "#4a148c",
      "boundElements": [
        {
          "id": "t_ingest_pipe",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_ingest_pipe",
      "x": 295,
      "y": 295,
      "width": 180,
      "height": 70,
      "text": "INGESTION PIPELINE\n(collect.py, pipeline.py)\nNormalizes raw source formats",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "ingest_pipe",
      "originalText": "INGESTION PIPELINE\n(collect.py, pipeline.py)\nNormalizes raw source formats",
      "autoResize": true
    },
    {
      "type": "arrow",
      "id": "a_usa_pipe",
      "x": 230,
      "y": 190,
      "width": 60,
      "height": 120,
      "points": [
        [
          0,
          0
        ],
        [
          60,
          120
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#3e2723",
      "strokeStyle": "solid",
      "startBinding": {
        "elementId": "src_usasp"
      },
      "endBinding": {
        "elementId": "ingest_pipe"
      }
    },
    {
      "type": "arrow",
      "id": "a_sec_pipe",
      "x": 230,
      "y": 330,
      "width": 60,
      "height": 0,
      "points": [
        [
          0,
          0
        ],
        [
          60,
          0
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#3e2723",
      "strokeStyle": "solid",
      "startBinding": {
        "elementId": "src_sec"
      },
      "endBinding": {
        "elementId": "ingest_pipe"
      }
    },
    {
      "type": "arrow",
      "id": "a_gnews_pipe",
      "x": 230,
      "y": 470,
      "width": 60,
      "height": 120,
      "points": [
        [
          0,
          0
        ],
        [
          60,
          -120
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#3e2723",
      "strokeStyle": "solid",
      "startBinding": {
        "elementId": "src_gnews"
      },
      "endBinding": {
        "elementId": "ingest_pipe"
      }
    },
    {
      "type": "rectangle",
      "id": "cat_quality",
      "x": 560,
      "y": 80,
      "width": 240,
      "height": 90,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#fff3e0",
      "fillStyle": "solid",
      "strokeColor": "#e65100",
      "boundElements": [
        {
          "id": "t_cat_quality",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_cat_quality",
      "x": 565,
      "y": 85,
      "width": 230,
      "height": 80,
      "text": "QUALITY (20% Weight)\n- Recall Events (SEC, News)\n- Quality Sentiment (News)\n- 10-K Quality Concerns (SEC)\n- ISO Certifications (News)",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "cat_quality",
      "originalText": "QUALITY (20% Weight)\n- Recall Events (SEC, News)\n- Quality Sentiment (News)\n- 10-K Quality Concerns (SEC)\n- ISO Certifications (News)",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "cat_compliance",
      "x": 560,
      "y": 190,
      "width": 240,
      "height": 90,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#fff3e0",
      "fillStyle": "solid",
      "strokeColor": "#e65100",
      "boundElements": [
        {
          "id": "t_cat_compliance",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_cat_compliance",
      "x": 565,
      "y": 195,
      "width": 230,
      "height": 80,
      "text": "COMPLIANCE (15% Weight)\n- Contract Adherence (USAsp)\n- Regulatory / Legal (SEC)\n- Sanctions Check (News)\n- ESG Signals (News)",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "cat_compliance",
      "originalText": "COMPLIANCE (15% Weight)\n- Contract Adherence (USAsp)\n- Regulatory / Legal (SEC)\n- Sanctions Check (News)\n- ESG Signals (News)",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "cat_responsiveness",
      "x": 560,
      "y": 300,
      "width": 240,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#fff3e0",
      "fillStyle": "solid",
      "strokeColor": "#e65100",
      "boundElements": [
        {
          "id": "t_cat_responsiveness",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_cat_responsiveness",
      "x": 565,
      "y": 305,
      "width": 230,
      "height": 70,
      "text": "RESPONSIVENESS (15% Weight)\n- News Sentiment (News)\n- Dispute / Lawsuit (SEC, News)",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "cat_responsiveness",
      "originalText": "RESPONSIVENESS (15% Weight)\n- News Sentiment (News)\n- Dispute / Lawsuit (SEC, News)",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "cat_strategic",
      "x": 560,
      "y": 400,
      "width": 240,
      "height": 90,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#fff3e0",
      "fillStyle": "solid",
      "strokeColor": "#e65100",
      "boundElements": [
        {
          "id": "t_cat_strategic",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_cat_strategic",
      "x": 565,
      "y": 405,
      "width": 230,
      "height": 80,
      "text": "STRATEGIC VALUE (15% Weight)\n- Revenue (SEC)\n- Employees (SEC)\n- Federal Contract Value (USAsp)\n- R&D / Innovation (SEC)",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "cat_strategic",
      "originalText": "STRATEGIC VALUE (15% Weight)\n- Revenue (SEC)\n- Employees (SEC)\n- Federal Contract Value (USAsp)\n- R&D / Innovation (SEC)",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "cat_cost",
      "x": 560,
      "y": 510,
      "width": 240,
      "height": 60,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#fff3e0",
      "fillStyle": "solid",
      "strokeColor": "#e65100",
      "boundElements": [
        {
          "id": "t_cat_cost",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_cat_cost",
      "x": 565,
      "y": 515,
      "width": 230,
      "height": 50,
      "text": "COST (15% Weight)\n- Federal Price Compliance (USAsp)",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "cat_cost",
      "originalText": "COST (15% Weight)\n- Federal Price Compliance (USAsp)",
      "autoResize": true
    },
    {
      "type": "arrow",
      "id": "a_pipe_qual",
      "x": 480,
      "y": 310,
      "width": 80,
      "height": 185,
      "points": [
        [
          0,
          0
        ],
        [
          80,
          -185
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#757575",
      "strokeStyle": "dashed",
      "startBinding": {
        "elementId": "ingest_pipe"
      },
      "endBinding": {
        "elementId": "cat_quality"
      }
    },
    {
      "type": "arrow",
      "id": "a_pipe_comp",
      "x": 480,
      "y": 330,
      "width": 80,
      "height": 95,
      "points": [
        [
          0,
          0
        ],
        [
          80,
          -95
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#757575",
      "strokeStyle": "dashed",
      "startBinding": {
        "elementId": "ingest_pipe"
      },
      "endBinding": {
        "elementId": "cat_compliance"
      }
    },
    {
      "type": "arrow",
      "id": "a_pipe_resp",
      "x": 480,
      "y": 330,
      "width": 80,
      "height": 10,
      "points": [
        [
          0,
          0
        ],
        [
          80,
          10
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#757575",
      "strokeStyle": "dashed",
      "startBinding": {
        "elementId": "ingest_pipe"
      },
      "endBinding": {
        "elementId": "cat_responsiveness"
      }
    },
    {
      "type": "arrow",
      "id": "a_pipe_strat",
      "x": 480,
      "y": 330,
      "width": 80,
      "height": 115,
      "points": [
        [
          0,
          0
        ],
        [
          80,
          115
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#757575",
      "strokeStyle": "dashed",
      "startBinding": {
        "elementId": "ingest_pipe"
      },
      "endBinding": {
        "elementId": "cat_strategic"
      }
    },
    {
      "type": "arrow",
      "id": "a_pipe_cost",
      "x": 480,
      "y": 350,
      "width": 80,
      "height": 190,
      "points": [
        [
          0,
          0
        ],
        [
          80,
          190
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#757575",
      "strokeStyle": "dashed",
      "startBinding": {
        "elementId": "ingest_pipe"
      },
      "endBinding": {
        "elementId": "cat_cost"
      }
    }
  ]
}
```
