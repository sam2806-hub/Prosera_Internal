# Prosera AI Insights Bot

An intelligent AI-powered insights bot for analyzing Prosera order data and providing real-time business intelligence through natural language queries.

## Features

- **AI-Powered Analysis**: Uses OpenAI GPT-3.5-turbo for intelligent order data analysis
- **Natural Language Queries**: Ask questions in plain English about your order data
- **Real-time Data**: Direct integration with Prosera API for up-to-date information
- **Comprehensive Analytics**: Order statistics, buyer insights, manufacturer analysis, and milestone tracking
- **Intelligent Responses**: Context-aware answers with specific numbers and actionable insights
- **Agentic AI System**: Advanced query planning and execution for complex data analysis
- **Fallback System**: Rule-based responses when AI is unavailable

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://star-knowledge.visualstudio.com/Prosera/_git/Prosera-AI-Insights
cd Prosera_AI

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your credentials
nano .env
```

Required environment variables:
- `OPENROUTER_API_KEY`: Your OpenAI API key (sk-proj-...)
- `OPENROUTER_BASE_URL`: OpenAI API base URL (https://api.openai.com/v1)
- `DJANGO_SECRET_KEY`: Django secret key (generate new one for production)

### 3. Database Setup

```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 4. Run the Application

```bash
# Start development server
python manage.py runserver

# Visit http://127.0.0.1:8000/prosera/bot/ for the chat interface
```

## Usage

### AI Insights Bot

The AI insights bot provides intelligent analysis of your Prosera order data through natural language queries. Simply ask questions and get instant insights!

**Sample Questions:**
- "How many orders do we have?"
- "What's our total revenue?"
- "Who are our top buyers?"
- "Show me orders with PAID status"
- "Which manufacturers have the most orders?"
- "Give me a summary of recent orders"
- "What's the average order value?"
- "Show me manufacturer performance"

### Main API Endpoint

#### AI Insights Endpoint
**`POST /prosera/api/ask/`** - The primary endpoint for AI-powered order insights

**Request Body:**
```json
{
  "question": "Your question about order data",
  "enterprise_id": 1
}
```

**Response:**
```json
{
  "question": "Your original question",
  "answer": "AI-generated response with insights",
  "data_summary": {
    "total_orders": 150,
    "data_timestamp": "2024-01-15T10:30:00Z"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Example Usage:**
```bash
curl -X POST http://localhost:8000/prosera/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Show me our top 5 buyers by revenue",
    "enterprise_id": 1
  }'
```

### How It Works

1. **Real-time Data Fetching**: The bot fetches fresh order data directly from the Prosera API
2. **Intelligent Analysis**: Analyzes data based on your question context (buyers, manufacturers, statuses, trends)
3. **AI-Powered Responses**: Uses OpenAI GPT-3.5-turbo to generate intelligent, context-aware answers
4. **Fallback System**: Provides rule-based responses when AI is unavailable
5. **Comprehensive Context**: Includes order statistics, buyer insights, manufacturer data, and milestone status information

## Configuration

### Django Settings

Key settings in `settings.py`:

```python
# OpenAI Configuration
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')  # Your OpenAI API key
OPENROUTER_BASE_URL = os.getenv('OPENROUTER_BASE_URL', 'https://api.openai.com/v1')

# Cache Configuration (Local Memory)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}
```

### AI Model Configuration

The insights bot uses OpenAI's GPT-3.5-turbo model. You can modify the model in `order_bot.py`:

```python
class OrderManagementBot:
    def __init__(self):
        self.model = "gpt-3.5-turbo"  # Change model here
        self.openai_client = openai.OpenAI(
            api_key=self.api_key,
            base_url=getattr(settings, 'OPENROUTER_BASE_URL', 'https://api.openai.com/v1')
        )
```

## Data Sources

The AI insights bot works with real-time data from the Prosera API, analyzing:

### Order Information
- **Order Details**: ID, buyer information, financial data (subtotal, tax, discount, grand total)
- **Product Data**: Number of products per order
- **Status Tracking**: Order status and milestone status with descriptions
- **Timestamps**: Creation and update dates
- **Purchase Orders**: PO numbers with manufacturer details

### Milestone Statuses
- **Status Lookup**: ID-based status system with names and descriptions
- **Common Statuses**: PAID, SHIPPED, QUOTE, EXPIRED, etc.
- **Revenue Tracking**: Revenue breakdown by status

### Analytics Capabilities
- **Buyer Analysis**: Top buyers by revenue, order count, product volume
- **Manufacturer Insights**: Performance metrics by manufacturer
- **Trend Analysis**: Time-based order patterns and growth
- **Financial Metrics**: Revenue totals, averages, and breakdowns

## Performance Features

### Real-time Processing
- **Live Data**: Fetches fresh data from Prosera API for each query
- **Intelligent Analysis**: Context-aware data processing based on question type
- **Fast Response**: Optimized data fetching and analysis algorithms
- **Fallback System**: Rule-based responses ensure reliability

### Agentic AI Capabilities
- **Query Planning**: Intelligent analysis of complex questions
- **Chunked Processing**: Handles large datasets efficiently (100+ orders per chunk)
- **Cost Estimation**: Evaluates query complexity before execution
- **User Confirmation**: Asks for approval on resource-intensive operations

## Deployment

### Production Setup

1. **Environment Variables**
```bash
export DJANGO_SECRET_KEY="your-production-secret-key"
export OPENROUTER_API_KEY="your-openai-api-key"
export OPENROUTER_BASE_URL="https://api.openai.com/v1"
export DATABASE_URL="postgresql://user:pass@localhost/prosera_ai"
```

2. **Database Migration**
```bash
python manage.py migrate --settings=Prosera_AI.settings_production
```

3. **Static Files**
```bash
python manage.py collectstatic --noinput
```

4. **Process Management**
```bash
# Use gunicorn for production
gunicorn Prosera_AI.wsgi:application --bind 0.0.0.0:8000

# Use celery for background tasks (optional)
celery -A Prosera_AI worker -l info
```

### Docker Deployment (Optional)

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["gunicorn", "Prosera_AI.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## Troubleshooting

### Common Issues

1. **OpenAI API Errors**
   - Check `OPENROUTER_API_KEY` is set correctly in `.env`
   - Verify OpenAI account has sufficient credits
   - Ensure `OPENROUTER_BASE_URL` points to `https://api.openai.com/v1`
   - Check rate limits and API quotas

2. **Prosera API Connection**
   - Verify network connectivity to `https://storeapiq.prosera.io`
   - Check if API endpoint is accessible
   - Ensure enterprise_id is valid

3. **No Data Returned**
   - Check if orders exist for the specified enterprise_id
   - Verify API response format hasn't changed
   - Check application logs for API errors

4. **AI Responses Not Working**
   - Verify OpenAI API key is valid and active
   - Check if fallback rule-based responses are working
   - Review application logs for AI service errors

### Logging

Enable detailed logging by adding to `settings.py`:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'prosera_ai.log',
        },
    },
    'loggers': {
        'prosera': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is proprietary software for Prosera AI analysis.

## Support

For support and questions:
- Check the troubleshooting section
- Review the API documentation
- Contact the development team

---

**Built with Django, OpenAI GPT-3.5-turbo, and real-time API integration for intelligent order management insights.**
