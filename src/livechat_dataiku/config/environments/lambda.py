"""
AWS Lambda environment configuration
"""
from ..settings import BaseConfig

class LambdaConfig(BaseConfig):
    """AWS Lambda configuration"""
    
    DEBUG: bool = False
    LOG_LEVEL: str = 'INFO'
    
    # Lambda-specific settings
    DEFAULT_BATCH_SIZE: int = 2000
    MAX_RETRIES: int = 3
    
    # Lambda execution settings
    TIMEOUT_SECONDS: int = 900  # 15 minutes max for Lambda
    MEMORY_SIZE: int = 1024  # MB
    
    # Default Lambda parameters
    DEFAULT_PROJECT_KEY: str = 'LIVECHAT_ANALYSIS'
    DEFAULT_DATASET_NAME: str = 'us_agent_conversations'
    
    # AWS-specific settings
    AWS_REGION: str = 'us-east-1'
    ENABLE_CLOUDWATCH_LOGS: bool = True