#!/usr/bin/env python3
"""
Local execution script for LiveChat to Dataiku pipeline
"""
import os
import sys
import logging
import argparse
from datetime import datetime

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from livechat_dataiku.pipeline import LiveChatDataPipeline
from livechat_dataiku.config.settings import get_config

def setup_logging(log_level: str = 'INFO'):
    """Set up logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(description='Run LiveChat to Dataiku pipeline locally')
    parser.add_argument('--project-key', 
                       default=None,
                       help='Dataiku project key')
    parser.add_argument('--dataset-name', 
                       default=None,
                       help='Dataiku dataset name')
    parser.add_argument('--environment', 
                       choices=['dev', 'prod'],
                       default='dev',
                       help='Environment configuration to use')
    parser.add_argument('--log-level',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO',
                       help='Logging level')
    
    args = parser.parse_args()
    
    # Set environment
    os.environ['ENVIRONMENT'] = args.environment
    
    # Setup logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    try:
        # Get configuration
        config = get_config()
        
        # Validate environment variables
        config.validate_required_vars()
        
        # Use provided arguments or fall back to config defaults
        project_key = args.project_key or config.DEFAULT_PROJECT_KEY
        dataset_name = args.dataset_name or config.DEFAULT_DATASET_NAME
        
        logger.info(f"Starting pipeline execution")
        logger.info(f"Environment: {args.environment}")
        logger.info(f"Project Key: {project_key}")
        logger.info(f"Dataset Name: {dataset_name}")
        
        start_time = datetime.now()
        
        # Initialize and run pipeline
        pipeline = LiveChatDataPipeline()
        result = pipeline.run_pipeline(project_key, dataset_name)
        
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()
        
        logger.info(f"Pipeline completed successfully in {execution_time:.2f} seconds")
        logger.info(f"Records processed: {result.get('records_processed', 0)}")
        
        return 0
        
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return 1
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}", exc_info=True)
        return 1

if __name__ == '__main__':
    sys.exit(main())