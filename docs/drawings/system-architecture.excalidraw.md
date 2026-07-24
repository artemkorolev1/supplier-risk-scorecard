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
      "x": 250,
      "y": 10,
      "text": "Supplier External Risk Scorecard \u2014 System Architecture",
      "fontSize": 24,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "originalText": "Supplier External Risk Scorecard \u2014 System Architecture",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "src_apis",
      "x": 50,
      "y": 100,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#e1f5fe",
      "fillStyle": "solid",
      "strokeColor": "#01579b",
      "strokeWidth": 2,
      "boundElements": [
        {
          "id": "t_src_apis",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_src_apis",
      "x": 55,
      "y": 105,
      "width": 170,
      "height": 70,
      "text": "External Data APIs\n- USAspending API\n- SEC EDGAR Search\n- Google News RSS",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "src_apis",
      "originalText": "External Data APIs\n- USAspending API\n- SEC EDGAR Search\n- Google News RSS",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "dagster",
      "x": 290,
      "y": 100,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#fff4e6",
      "fillStyle": "solid",
      "strokeColor": "#d9480f",
      "strokeWidth": 2,
      "boundElements": [
        {
          "id": "t_dagster",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_dagster",
      "x": 295,
      "y": 105,
      "width": 170,
      "height": 70,
      "text": "Dagster Orchestrator\n- Central Scheduler\n- Asset-Based Pipelines\n- Error Handling",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "dagster",
      "originalText": "Dagster Orchestrator\n- Central Scheduler\n- Asset-Based Pipelines\n- Error Handling",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "database",
      "x": 530,
      "y": 100,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeColor": "#0b7285",
      "strokeWidth": 2,
      "boundElements": [
        {
          "id": "t_database",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_database",
      "x": 535,
      "y": 105,
      "width": 170,
      "height": 70,
      "text": "Storage Layer\n- PostgreSQL DB\n- pgvector (Embeddings)\n- Raw & Cleaned Tables",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "database",
      "originalText": "Storage Layer\n- PostgreSQL DB\n- pgvector (Embeddings)\n- Raw & Cleaned Tables",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "fastapi",
      "x": 290,
      "y": 240,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#f3f0ff",
      "fillStyle": "solid",
      "strokeColor": "#5f3dc4",
      "strokeWidth": 2,
      "boundElements": [
        {
          "id": "t_fastapi",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_fastapi",
      "x": 295,
      "y": 245,
      "width": 170,
      "height": 70,
      "text": "FastAPI Backend\n- Scorecard Endpoints\n- API Gateway\n- Authentication",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "fastapi",
      "originalText": "FastAPI Backend\n- Scorecard Endpoints\n- API Gateway\n- Authentication",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "langgraph",
      "x": 530,
      "y": 240,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#f3f0ff",
      "fillStyle": "solid",
      "strokeColor": "#5f3dc4",
      "strokeWidth": 2,
      "boundElements": [
        {
          "id": "t_langgraph",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_langgraph",
      "x": 535,
      "y": 245,
      "width": 170,
      "height": 70,
      "text": "LangGraph AI Engine\n- Scoring Workflows\n- Source Citations\n- Dynamic Evaluation",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "langgraph",
      "originalText": "LangGraph AI Engine\n- Scoring Workflows\n- Source Citations\n- Dynamic Evaluation",
      "autoResize": true
    },
    {
      "type": "rectangle",
      "id": "streamlit",
      "x": 50,
      "y": 240,
      "width": 180,
      "height": 80,
      "roundness": {
        "type": 3
      },
      "backgroundColor": "#fff0f6",
      "fillStyle": "solid",
      "strokeColor": "#c2255c",
      "strokeWidth": 2,
      "boundElements": [
        {
          "id": "t_streamlit",
          "type": "text"
        }
      ]
    },
    {
      "type": "text",
      "id": "t_streamlit",
      "x": 55,
      "y": 245,
      "width": 170,
      "height": 70,
      "text": "Streamlit Dashboard\n- Risk Visualization\n- Supplier Searches\n- Dynamic Gauges",
      "fontSize": 12,
      "fontFamily": 1,
      "strokeColor": "#1e1e1e",
      "textAlign": "center",
      "verticalAlign": "middle",
      "containerId": "streamlit",
      "originalText": "Streamlit Dashboard\n- Risk Visualization\n- Supplier Searches\n- Dynamic Gauges",
      "autoResize": true
    },
    {
      "type": "arrow",
      "id": "a_apis_dagster",
      "x": 230,
      "y": 140,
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
        "elementId": "src_apis"
      },
      "endBinding": {
        "elementId": "dagster"
      }
    },
    {
      "type": "arrow",
      "id": "a_dagster_db",
      "x": 470,
      "y": 140,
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
        "elementId": "dagster"
      },
      "endBinding": {
        "elementId": "database"
      }
    },
    {
      "type": "arrow",
      "id": "a_db_fastapi",
      "x": 620,
      "y": 180,
      "width": 240,
      "height": 60,
      "points": [
        [
          0,
          0
        ],
        [
          0,
          30
        ],
        [
          -240,
          30
        ],
        [
          -240,
          60
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#3e2723",
      "strokeStyle": "solid",
      "startBinding": {
        "elementId": "database"
      },
      "endBinding": {
        "elementId": "fastapi"
      }
    },
    {
      "type": "arrow",
      "id": "a_fastapi_langgraph",
      "x": 470,
      "y": 280,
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
        "elementId": "fastapi"
      },
      "endBinding": {
        "elementId": "langgraph"
      }
    },
    {
      "type": "arrow",
      "id": "a_fastapi_streamlit",
      "x": 290,
      "y": 280,
      "width": 60,
      "height": 0,
      "points": [
        [
          0,
          0
        ],
        [
          -60,
          0
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#3e2723",
      "strokeStyle": "solid",
      "startBinding": {
        "elementId": "fastapi"
      },
      "endBinding": {
        "elementId": "streamlit"
      }
    },
    {
      "type": "arrow",
      "id": "a_streamlit_user",
      "x": 140,
      "y": 240,
      "width": 0,
      "height": 60,
      "points": [
        [
          0,
          0
        ],
        [
          0,
          -60
        ]
      ],
      "endArrowhead": "arrow",
      "strokeColor": "#3e2723",
      "strokeStyle": "solid",
      "startBinding": {
        "elementId": "streamlit"
      },
      "endBinding": {
        "elementId": "src_apis"
      }
    }
  ]
}
```
