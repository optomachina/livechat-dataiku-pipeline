# API Documentation

## LiveChatDataPipeline Class

The main pipeline class responsible for extracting data from LiveChat and loading it into Dataiku.

### Constructor

```python
from src.livechat_dataiku.pipeline import LiveChatDataPipeline

pipeline = LiveChatDataPipeline()
```

### Methods

#### `run_pipeline(project_key: str, dataset_name: str) -> Dict[str, Any]`

Executes the complete pipeline from data extraction to loading.

**Parameters:**
- `project_key` (str): Dataiku project key where data will be loaded
- `dataset_name` (str): Name of the dataset to create/update in Dataiku

**Returns:**
- Dict containing execution results including records processed and execution time

**Example:**
```python
result = pipeline.run_pipeline('LIVECHAT_ANALYSIS', 'us_agent_conversations')
print(f"Processed {result['records_processed']} records")
```

## Configuration Classes

### BaseConfig

Base configuration class with common settings.

**Environment Variables:**
- `LIVECHAT_ACCESS_TOKEN`: LiveChat API access token
- `LIVECHAT_ORG_ID`: LiveChat organization ID  
- `LIVECHAT_ACCOUNT_ID`: LiveChat account ID
- `LIVECHAT_BASE64_TOKEN`: Base64 encoded token for authentication
- `DATAIKU_URL`: Dataiku DSS instance URL
- `DATAIKU_API_KEY`: Dataiku API key
- `DEBUG`: Enable debug mode (default: False)
- `LOG_LEVEL`: Logging level (default: INFO)
- `BATCH_SIZE`: Records per batch (default: 1000)
- `MAX_RETRIES`: Maximum retry attempts (default: 3)

### Environment-Specific Configurations

#### DevConfig
- Smaller batch sizes for testing
- Debug mode enabled
- Detailed logging

#### ProdConfig  
- Larger batch sizes for efficiency
- Production monitoring enabled
- Error alerting

#### LambdaConfig
- AWS Lambda optimized settings
- CloudWatch integration
- Memory and timeout configurations

## Usage Examples

### Local Execution

```python
#!/usr/bin/env python3
import os
from src.livechat_dataiku.pipeline import LiveChatDataPipeline
from src.livechat_dataiku.config.settings import get_config

# Set environment
os.environ['ENVIRONMENT'] = 'dev'

# Get configuration  
config = get_config()
config.validate_required_vars()

# Run pipeline
pipeline = LiveChatDataPipeline()
result = pipeline.run_pipeline(
    config.DEFAULT_PROJECT_KEY,
    config.DEFAULT_DATASET_NAME
)
```

### AWS Lambda

```python
import json
import os

def lambda_handler(event, context):
    os.environ['ENVIRONMENT'] = 'lambda'
    
    from src.livechat_dataiku.pipeline import LiveChatDataPipeline
    
    pipeline = LiveChatDataPipeline()
    result = pipeline.run_pipeline(
        event.get('project_key', 'LIVECHAT_ANALYSIS'),
        event.get('dataset_name', 'us_agent_conversations')
    )
    
    return {
        'statusCode': 200,
        'body': json.dumps(result)
    }
```

## Error Handling

The pipeline includes comprehensive error handling:

- **Configuration Errors**: Missing environment variables
- **API Errors**: LiveChat or Dataiku API failures  
- **Data Processing Errors**: Invalid data formats
- **Network Errors**: Connection timeouts and retries

All errors are logged with detailed information for debugging.