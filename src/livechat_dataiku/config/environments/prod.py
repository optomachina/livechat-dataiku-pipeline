"""
Production environment configuration
"""
from ..settings import BaseConfig

class ProdConfig(BaseConfig):
    """Production configuration"""
    
    DEBUG: bool = False
    LOG_LEVEL: str = 'INFO'
    
    # Production-specific settings
    DEFAULT_BATCH_SIZE: int = 5000  # Larger batches for efficiency
    MAX_RETRIES: int = 5
    
    # Production data sources
    DEFAULT_PROJECT_KEY: str = 'LIVECHAT_ANALYSIS'
    DEFAULT_DATASET_NAME: str = 'us_agent_conversations'
    
    # Additional production settings
    ENABLE_MONITORING: bool = True
    ALERT_ON_ERRORS: bool = True