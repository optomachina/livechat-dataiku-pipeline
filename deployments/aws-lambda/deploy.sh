#!/bin/bash

# AWS Lambda Deployment Script for LiveChat to Dataiku Pipeline
# Updated for new project structure

set -e

echo "🚀 Creating deployment package for AWS Lambda..."

# Navigate to project root
cd ../../

# Clean previous builds
rm -rf deployments/aws-lambda/package/
rm -f deployments/aws-lambda/lambda-deployment.zip

# Create package directory
mkdir -p deployments/aws-lambda/package

# Install dependencies using Lambda-specific requirements
pip install -r deployments/aws-lambda/requirements-lambda.txt -t deployments/aws-lambda/package/

# Copy source code (entire src directory)
cp -r src/ deployments/aws-lambda/package/

# Copy Lambda handler
cp deployments/aws-lambda/lambda_function.py deployments/aws-lambda/package/

# Create deployment zip
cd deployments/aws-lambda/package
zip -r ../lambda-deployment.zip . -x "*.pyc" "*__pycache__*"
cd ..

echo "✅ Deployment package created: lambda-deployment.zip"
echo "📦 Package size: $(du -h lambda-deployment.zip | cut -f1)"
echo ""
echo "📋 Next steps:"
echo "1. Create Lambda function in AWS console or use AWS CLI:"
echo "   aws lambda create-function --function-name livechat-dataiku-pipeline \\"
echo "     --runtime python3.9 --role arn:aws:iam::ACCOUNT:role/lambda-role \\"
echo "     --handler lambda_function.lambda_handler \\"
echo "     --zip-file fileb://lambda-deployment.zip"
echo ""
echo "2. Configure environment variables:"
echo "   - LIVECHAT_ACCESS_TOKEN"
echo "   - LIVECHAT_ORG_ID" 
echo "   - LIVECHAT_ACCOUNT_ID"
echo "   - LIVECHAT_BASE64_TOKEN"
echo "   - DKU_DSS_URL"
echo "   - DKU_API_KEY"
echo "   - ENVIRONMENT=lambda"
echo ""
echo "3. Set up EventBridge trigger for scheduled execution"
echo "4. Test with: aws lambda invoke --function-name livechat-dataiku-pipeline response.json"