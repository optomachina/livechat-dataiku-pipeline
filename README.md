# LiveChat to Dataiku Pipeline

This project provides a Python pipeline to extract LiveChat conversations from US agents over the last month and import them into a new Dataiku project.

## Prerequisites

- LiveChat API access token and organization ID
- Dataiku instance with API access
- AWS Lambda (optional, for scheduled execution)
- Python 3.8+

## Setup

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd livechat-dataiku-pipeline
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your actual credentials
   ```

4. **Set environment variables:**
   ```bash
   export LIVECHAT_ACCESS_TOKEN="your_token"
   export LIVECHAT_ORG_ID="your_org_id"
   export DKU_DSS_URL="https://your-dataiku-instance.com"
   export DKU_API_KEY="your_api_key"
   ```

## Usage

### Run Locally
```bash
python livechat_to_dataiku.py
```

### Deploy to AWS Lambda

1. **Create deployment package:**
   ```bash
   pip install -r requirements.txt -t .
   zip -r lambda-deployment.zip .
   ```

2. **Create Lambda function:**
   - Runtime: Python 3.8+
   - Handler: lambda_function.lambda_handler
   - Upload the zip file
   - Set environment variables in Lambda configuration

3. **Set up scheduled execution:**
   - Use EventBridge to trigger monthly
   - Example payload:
     ```json
     {
       "project_key": "LIVECHAT_ANALYSIS",
       "dataset_name": "us_agent_conversations"
     }
     ```

## Features

- Fetches LiveChat conversations from the last 30 days
- Filters for US-based agents only
- Processes chat messages and metadata
- Creates/updates Dataiku projects and datasets automatically
- Handles pagination for large datasets
- Error handling and logging

## Data Schema

The pipeline extracts the following fields:
- `chat_id`: Unique chat identifier
- `thread_id`: Thread identifier
- `timestamp`: Message timestamp
- `author_id`: Message author ID
- `author_type`: Agent or customer
- `message_text`: Message content
- `message_type`: Type of message
- `chat_started_at`: Chat start time
- `chat_ended_at`: Chat end time
- `customer_id`: Customer identifier
- `customer_name`: Customer name
- `customer_email`: Customer email

## API Rate Limits

- LiveChat: 25 chats per request, pagination supported
- Dataiku: Standard API limits apply

## Authentication

This pipeline uses **Basic Authentication** with LiveChat API v3.5. The following endpoints are confirmed working:

- ✅ `POST /agent/action/list_chats` - Lists chat conversations with filters
- ❌ Most other endpoints require additional permissions (RBAC access denied)

### Required Environment Variables:
- `LIVECHAT_ACCESS_TOKEN` - Your LiveChat API token
- `LIVECHAT_ORG_ID` - Your LiveChat organization ID  
- `LIVECHAT_ACCOUNT_ID` - Your LiveChat account ID (same as org ID)
- `LIVECHAT_BASE64_TOKEN` - Pre-encoded Basic Auth token

## Troubleshooting

1. **Authentication errors:** Verify API keys and permissions
2. **No data found:** Check date range and agent location filters
3. **Dataiku upload fails:** Ensure project permissions and connection settings
4. **API access issues:** This implementation only works with `POST /agent/action/list_chats` endpoint
5. **RBAC errors:** Most LiveChat API endpoints require additional permissions not included in this token