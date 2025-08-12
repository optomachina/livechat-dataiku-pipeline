# LiveChat to Dataiku Pipeline

A professional-grade data pipeline for extracting conversation data from LiveChat API and loading it into Dataiku DSS for analysis. Supports multiple deployment methods and environments with comprehensive configuration management.

## 🚀 Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd livechat-dataiku-pipeline

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies  
pip install -r requirements/dev.txt

# Configure environment
cp .env.example .env
# Edit .env with your credentials

# Run locally
python deployments/local/run_pipeline.py --environment dev
```

## 📁 Project Structure

```
livechat-dataiku-pipeline/
├── src/livechat_dataiku/          # Main package
│   ├── pipeline.py                # Core pipeline logic
│   ├── config/                    # Configuration management
│   │   ├── settings.py            # Base configuration
│   │   └── environments/          # Environment-specific configs
│   └── utils/                     # Utility functions
├── deployments/                   # Deployment configurations
│   ├── aws-lambda/               # AWS Lambda deployment
│   └── local/                    # Local execution scripts
├── tests/                        # Test suite
│   ├── unit/                     # Unit tests
│   └── integration/              # Integration tests
├── data/                         # Data storage
│   ├── samples/                  # Sample data files
│   └── outputs/                  # Pipeline outputs
├── docs/                         # Documentation
├── dashboards/                   # Analytics dashboards
├── scripts/                      # Utility scripts
└── requirements/                 # Environment-specific requirements
```

## ⚙️ Configuration

The pipeline supports environment-specific configurations:

- **dev**: Development with debug logging and smaller batches
- **prod**: Production optimized with monitoring
- **lambda**: AWS Lambda optimized settings

### Required Environment Variables

```bash
# LiveChat Configuration
LIVECHAT_ACCESS_TOKEN=your_access_token
LIVECHAT_ORG_ID=your_org_id
LIVECHAT_ACCOUNT_ID=your_account_id
LIVECHAT_BASE64_TOKEN=your_base64_token

# Dataiku Configuration
DKU_DSS_URL=https://your-dataiku-instance.com
DKU_API_KEY=your_dataiku_api_key

# Environment
ENVIRONMENT=dev  # dev/prod/lambda
```

## 🚢 Deployment Options

### Local Development

```bash
cd deployments/local
python run_pipeline.py --environment dev --log-level DEBUG
```

### Production Server

```bash
python run_pipeline.py --environment prod \
  --project-key LIVECHAT_ANALYSIS \
  --dataset-name production_conversations
```

### AWS Lambda

```bash
cd deployments/aws-lambda
./deploy.sh
```

For detailed deployment instructions, see [docs/deployment_guide.md](docs/deployment_guide.md).

## 📊 Analytics Dashboards

The project includes pre-built analytics dashboards:

```bash
cd dashboards
python generate_dashboard.py
```

Generates:
- **KPI Dashboard**: Key performance indicators
- **Agent Performance**: Individual and team metrics
- **Time Analysis**: Volume patterns and peak hours
- **Geographic Analysis**: Customer distribution
- **Manager Insights**: Executive summary

## 🧪 Testing

```bash
# Run unit tests
python -m pytest tests/unit/ -v

# Run integration tests
python -m pytest tests/integration/ -v

# Run with coverage
python -m pytest --cov=src/livechat_dataiku tests/
```

## 📚 Documentation

- **[API Documentation](docs/api_documentation.md)** - Detailed API reference
- **[Deployment Guide](docs/deployment_guide.md)** - Step-by-step deployment
- **[Configuration Guide](docs/configuration.md)** - Environment setup

## 🛠️ Development

```bash
# Install development dependencies
pip install -r requirements/dev.txt

# Code formatting
black src/ tests/

# Linting
flake8 src/ tests/

# Type checking
mypy src/
```

## 📈 Features

### Data Pipeline
- Automated data extraction from LiveChat API
- Configurable batch processing
- Error handling and retry logic
- Comprehensive logging

### Multi-Environment Support
- Development, production, and Lambda configurations
- Environment-specific optimizations
- Flexible deployment options

### Monitoring & Analytics
- Built-in performance monitoring
- Pre-built analytics dashboards
- Detailed execution metrics

## 🔧 API Compatibility

**Supported LiveChat API v3.5 endpoints:**
- ✅ `POST /agent/action/list_chats` - List conversations with filters
- ❌ Most other endpoints require additional RBAC permissions

**Data Extraction:**
- Conversations from US-based agents
- Message content and metadata
- Customer information
- Timestamps and chat duration

## 🚨 Troubleshooting

Common issues and solutions:

1. **Authentication Errors**: Verify API credentials in `.env`
2. **Missing Data**: Check date ranges and agent filters
3. **Deployment Issues**: Ensure all dependencies are installed
4. **Permission Errors**: Verify Dataiku project access

For detailed troubleshooting, see [docs/troubleshooting.md](docs/troubleshooting.md).

## 📄 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Submit a pull request

For development setup and contribution guidelines, see [docs/contributing.md](docs/contributing.md).