#!/bin/bash

# AWS Lambda Deployment Script for LiveChat to Dataiku Pipeline

set -e

echo "Creating deployment package for AWS Lambda..."

# Clean previous builds
rm -rf package/
rm -f lambda-deployment.zip

# Create package directory
mkdir package

# Install dependencies
pip install -r requirements.txt -t package/

# Copy source files
cp livechat_to_dataiku.py package/
cp lambda_function.py package/

# Create deployment zip
cd package
zip -r ../lambda-deployment.zip .
cd ..

echo "Deployment package created: lambda-deployment.zip"
echo ""
echo "Next steps:"
echo "1. Create Lambda function in AWS console"
echo "2. Upload lambda-deployment.zip"
echo "3. Set handler to: lambda_function.lambda_handler"
echo "4. Configure environment variables:"
echo "   - LIVECHAT_ACCESS_TOKEN"
echo "   - LIVECHAT_ORG_ID"
echo "   - DKU_DSS_URL"
echo "   - DKU_API_KEY"
echo "5. Set up EventBridge trigger for monthly execution"