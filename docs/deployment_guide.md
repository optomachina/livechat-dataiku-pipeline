# Deployment Guide

## Prerequisites

- Python 3.8 or higher
- Access to LiveChat API
- Dataiku DSS instance with API access
- AWS account (for Lambda deployment)

## Environment Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd livechat-dataiku-pipeline
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements/dev.txt
```

### 4. Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# LiveChat Configuration
LIVECHAT_ACCESS_TOKEN=your_access_token
LIVECHAT_ORG_ID=your_org_id
LIVECHAT_ACCOUNT_ID=your_account_id
LIVECHAT_BASE64_TOKEN=your_base64_token

# Dataiku Configuration  
DKU_DSS_URL=https://your-dataiku-instance.com
DKU_API_KEY=your_api_key

# Environment
ENVIRONMENT=dev
DEBUG=true
LOG_LEVEL=DEBUG
```

## Local Deployment

### Development Environment

```bash
cd deployments/local
python run_pipeline.py --environment dev --log-level DEBUG
```

### Production Environment

```bash
python run_pipeline.py --environment prod --project-key LIVECHAT_ANALYSIS --dataset-name production_conversations
```

### Command Line Options

- `--project-key`: Dataiku project key
- `--dataset-name`: Target dataset name
- `--environment`: Configuration environment (dev/prod)  
- `--log-level`: Logging level (DEBUG/INFO/WARNING/ERROR)

## AWS Lambda Deployment

### 1. Prepare Deployment Package

```bash
cd deployments/aws-lambda
chmod +x deploy.sh
./deploy.sh
```

### 2. Create Lambda Function

```bash
aws lambda create-function \
  --function-name livechat-dataiku-pipeline \
  --runtime python3.9 \
  --role arn:aws:iam::ACCOUNT:role/lambda-execution-role \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://lambda-deployment.zip \
  --timeout 900 \
  --memory-size 1024
```

### 3. Set Environment Variables

```bash
aws lambda update-function-configuration \
  --function-name livechat-dataiku-pipeline \
  --environment Variables='{
    "LIVECHAT_ACCESS_TOKEN":"your_token",
    "LIVECHAT_ORG_ID":"your_org_id",
    "LIVECHAT_ACCOUNT_ID":"your_account_id", 
    "DATAIKU_URL":"your_dataiku_url",
    "DATAIKU_API_KEY":"your_api_key",
    "ENVIRONMENT":"lambda"
  }'
```

### 4. Test Lambda Function

```bash
aws lambda invoke \
  --function-name livechat-dataiku-pipeline \
  --payload '{"project_key":"LIVECHAT_ANALYSIS","dataset_name":"us_agent_conversations"}' \
  response.json

cat response.json
```

## Scheduling

### AWS EventBridge (CloudWatch Events)

Create a scheduled rule to run the pipeline:

```bash
aws events put-rule \
  --name "livechat-pipeline-schedule" \
  --schedule-expression "rate(1 hour)"

aws events put-targets \
  --rule "livechat-pipeline-schedule" \
  --targets "Id"="1","Arn"="arn:aws:lambda:REGION:ACCOUNT:function:livechat-dataiku-pipeline"
```

### Cron Job (Local/Server)

Add to crontab for hourly execution:

```bash
crontab -e
```

Add line:
```bash
0 * * * * cd /path/to/livechat-dataiku-pipeline && python deployments/local/run_pipeline.py --environment prod
```

## Monitoring

### CloudWatch Logs (Lambda)

View logs in AWS CloudWatch:
- Log group: `/aws/lambda/livechat-dataiku-pipeline`
- Monitor execution time, errors, and data volumes

### Local Logging

Logs are written to stdout/stderr and can be redirected:

```bash
python run_pipeline.py --log-level INFO > pipeline.log 2>&1
```

## Troubleshooting

See [troubleshooting.md](troubleshooting.md) for common issues and solutions.