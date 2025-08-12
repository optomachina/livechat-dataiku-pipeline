"""
AWS Lambda handler for LiveChat to Dataiku pipeline
Updated to use new package structure and configuration management
"""
import json
import boto3
import logging
import os
from typing import Dict, Any

# Set up logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler for processing LiveChat data to Dataiku
    
    Args:
        event: Lambda event containing configuration parameters
        context: Lambda context (unused)
        
    Returns:
        Dict containing status code and response message
    """
    try:
        # Set environment for Lambda configuration
        os.environ['ENVIRONMENT'] = 'lambda'
        
        # Import after setting environment
        from src.livechat_dataiku.pipeline import LiveChatDataPipeline
        from src.livechat_dataiku.config.settings import get_config
        
        # Get configuration
        config = get_config()
        config.validate_required_vars()
        
        # Extract parameters from event
        project_key = event.get('project_key', config.DEFAULT_PROJECT_KEY)
        dataset_name = event.get('dataset_name', config.DEFAULT_DATASET_NAME)
        
        logger.info(f"Starting pipeline for project: {project_key}, dataset: {dataset_name}")
        
        # Initialize and run pipeline
        pipeline = LiveChatDataPipeline()
        result = pipeline.run_pipeline(project_key, dataset_name)
        
        logger.info("Pipeline completed successfully")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Pipeline executed successfully',
                'project_key': project_key,
                'dataset_name': dataset_name,
                'records_processed': result.get('records_processed', 0),
                'execution_time': result.get('execution_time', 0)
            })
        }
        
    except ValueError as e:
        logger.error(f"Configuration error: {str(e)}")
        return {
            'statusCode': 400,
            'body': json.dumps({
                'error': 'Configuration error',
                'message': str(e)
            })
        }
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Pipeline execution failed',
                'message': str(e)
            })
        }