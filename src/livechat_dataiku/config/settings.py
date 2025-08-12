"""
Base configuration settings for LiveChat-Dataiku pipeline
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class BaseConfig:
    """Base configuration class with common settings"""
    
    # LiveChat API Configuration
    LIVECHAT_ACCESS_TOKEN: Optional[str] = os.getenv('LIVECHAT_ACCESS_TOKEN')
    LIVECHAT_ORG_ID: Optional[str] = os.getenv('LIVECHAT_ORG_ID')
    LIVECHAT_ACCOUNT_ID: Optional[str] = os.getenv('LIVECHAT_ACCOUNT_ID')
    LIVECHAT_BASE64_TOKEN: Optional[str] = os.getenv('LIVECHAT_BASE64_TOKEN')
    
    # Dataiku Configuration
    DATAIKU_URL: Optional[str] = os.getenv('DKU_DSS_URL')
    DATAIKU_API_KEY: Optional[str] = os.getenv('DKU_API_KEY')
    
    # General Settings
    DEBUG: bool = os.getenv('DEBUG', 'False').lower() == 'true'
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    
    # Data Processing
    DEFAULT_BATCH_SIZE: int = int(os.getenv('BATCH_SIZE', '1000'))
    MAX_RETRIES: int = int(os.getenv('MAX_RETRIES', '3'))
    
    @classmethod
    def validate_required_vars(cls) -> None:
        """Validate that all required environment variables are set"""
        required_vars = [
            'LIVECHAT_ACCESS_TOKEN',
            'LIVECHAT_ORG_ID', 
            'LIVECHAT_ACCOUNT_ID',
            'DATAIKU_URL',
            'DATAIKU_API_KEY'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not getattr(cls, var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

def get_config():
    """Get the current configuration based on environment"""
    env = os.getenv('ENVIRONMENT', 'dev').lower()
    
    if env == 'prod':
        from .environments.prod import ProdConfig
        return ProdConfig
    elif env == 'lambda':
        from .environments.lambda import LambdaConfig
        return LambdaConfig
    else:
        from .environments.dev import DevConfig
        return DevConfig