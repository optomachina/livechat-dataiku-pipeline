"""
Development environment configuration
"""
from ..settings import BaseConfig

class DevConfig(BaseConfig):
    """Development configuration"""
    
    DEBUG: bool = True
    LOG_LEVEL: str = 'DEBUG'
    
    # Development-specific settings
    DEFAULT_BATCH_SIZE: int = 100  # Smaller batches for testing
    MAX_RETRIES: int = 2
    
    # Development data sources
    DEFAULT_PROJECT_KEY: str = 'LIVECHAT_DEV'
    DEFAULT_DATASET_NAME: str = 'dev_conversations'