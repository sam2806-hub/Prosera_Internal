# Prosera AI Order Management API

Simple question-answer API for order data analysis without sessions or user management.

## Main Endpoint

### POST /api/ask/
Ask any question about your order data and get AI-powered insights.

**Request:**
```json
{
    "question": "What are the sales trends for last 30 days?"
}
```

**Response:**
```json
{
    "question": "What are the sales trends for last 30 days?",
    "answer": "Based on the last 30 days of data, here are the key trends: ...",
    "context_used": ["summary_stats", "trends"],
    "timestamp": "2025-10-01T14:20:25+05:30"
}
```

## Sample Questions

### Business Analytics
```bash
curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Show me sales summary for last 30 days"}'

curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the current order trends?"}'

curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Which buyers are most active?"}'
```

### Predictions & Forecasting
```bash
curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Predict orders for next month"}'

curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "What will be the revenue forecast for next quarter?"}'
```

### Manufacturer Analysis
```bash
curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Show manufacturer performance analysis"}'

curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Which manufacturers have the highest order volumes?"}'
```

### Business Recommendations
```bash
curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "What recommendations do you have for increasing sales?"}'

curl -X POST http://127.0.0.1:8001/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Analyze payment patterns and suggest improvements"}'
```

## Data Endpoints (Optional)

### GET /api/data/summary/?days=30
Get raw summary statistics

### GET /api/data/trends/?days=90
Get trend analysis data

### GET /api/data/predictions/?days_ahead=30
Get prediction data

### GET /api/data/manufacturers/
Get manufacturer insights

### GET /api/data/orders/?page=1&per_page=20
Get orders list with pagination

## Admin Endpoints

### POST /api/admin/sync/
Sync fresh data from Prosera API
```json
{
    "enterprise_id": 1
}
```

### GET /api/admin/report/?days=30
Generate comprehensive AI business report

## Error Handling

All endpoints return consistent error format:
```json
{
    "error": "Error description",
    "details": "Detailed error message (in development)"
}
```

## Setup Requirements

1. Add to `.env` file:
```
OPENROUTER_API_KEY=your_openrouter_api_key
PROSERA_API_TOKEN=your_prosera_bearer_token
```

Get your OpenRouter API key from: https://openrouter.ai/keys

2. Sync initial data:
```bash
python manage.py sync_prosera_data --enterprise-id 1
```

3. Start server:
```bash
python manage.py runserver 8001
```
