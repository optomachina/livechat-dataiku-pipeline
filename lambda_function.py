import json
import boto3
from livechat_to_dataiku import LiveChatDataPipeline

def lambda_handler(event, context):
    try:
        pipeline = LiveChatDataPipeline()
        
        project_key = event.get('project_key', 'LIVECHAT_ANALYSIS')
        dataset_name = event.get('dataset_name', 'us_agent_conversations')
        
        pipeline.run_pipeline(project_key, dataset_name)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'LiveChat data pipeline completed successfully',
                'project_key': project_key,
                'dataset_name': dataset_name
            })
        }
        
    except Exception as e:
        print(f"Error in lambda function: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'message': 'Pipeline failed'
            })
        }