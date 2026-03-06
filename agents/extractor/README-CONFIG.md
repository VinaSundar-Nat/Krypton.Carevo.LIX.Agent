# Configuration Guide

## Overview

The LinkedIn Job Extractor Agent uses a centralized configuration system that supports multiple environments:
- **local**: Development on your local machine
- **development**: Shared development environment (uses AWS Secrets Manager)
- **production**: Production environment (uses AWS Secrets Manager + IAM roles)

## Configuration Files

### 1. `config.py`
Central configuration management that:
- Loads environment-specific settings
- Retrieves secrets from AWS Secrets Manager (dev/prod)
- Falls back to `.env` file (local only)

### 2. `.env` (local only - not committed to git)
```bash
ENV=local

# BrowserBase
BROWSERBASE_API_KEY=bb_abc123...
BROWSERBASE_PROJECT_ID=proj_xyz789...

# LinkedIn
LINKEDIN_EMAIL=your.email@example.com
LINKEDIN_PASSWORD=your_password

# AWS Bedrock (local only)
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=secret...
AWS_REGION_NAME=us-east-1
```

### 3. AWS Secrets Manager (dev/prod)
Store secrets in AWS Secrets Manager with this structure:

```json
{
  "LINKEDIN_EMAIL": "your.email@example.com",
  "LINKEDIN_PASSWORD": "your_password",
  "BROWSERBASE_API_KEY": "bb_abc123...",
  "BROWSERBASE_PROJECT_ID": "proj_xyz789..."
}
```

## Environment Setup

### Local Development

1. **Copy `.env.example` to `.env`:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` with your credentials:**
   ```bash
   ENV=local
   BROWSERBASE_API_KEY=your_key
   LINKEDIN_EMAIL=your_email
   # ... etc
   ```

3. **Run the agent:**
   ```bash
   python -m agents.extractor.src.agent
   ```

### Development Environment

1. **Create AWS Secret:**
   ```bash
   aws secretsmanager create-secret \
     --name dev/linkedin-extractor \
     --secret-string '{
       "LINKEDIN_EMAIL": "dev@example.com",
       "LINKEDIN_PASSWORD": "dev_password",
       "BROWSERBASE_API_KEY": "bb_dev_key",
       "BROWSERBASE_PROJECT_ID": "proj_dev_id"
     }' \
     --region us-east-1
   ```

2. **Set environment variables:**
   ```bash
   export ENV=development
   export DEV_SECRET_ARN=arn:aws:secretsmanager:us-east-1:123456789012:secret:dev/linkedin-extractor
   ```

3. **Ensure IAM permissions:**
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "secretsmanager:GetSecretValue"
         ],
         "Resource": "arn:aws:secretsmanager:us-east-1:*:secret:dev/linkedin-extractor*"
       },
       {
         "Effect": "Allow",
         "Action": [
           "bedrock:InvokeModel"
         ],
         "Resource": "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-5-sonnet-20241022-v2:0"
       }
     ]
   }
   ```

### Production Environment

1. **Create AWS Secret:**
   ```bash
   aws secretsmanager create-secret \
     --name prod/linkedin-extractor \
     --secret-string '{
       "LINKEDIN_EMAIL": "prod@example.com",
       "LINKEDIN_PASSWORD": "prod_password",
       "BROWSERBASE_API_KEY": "bb_prod_key",
       "BROWSERBASE_PROJECT_ID": "proj_prod_id"
     }' \
     --region us-east-1
   ```

2. **Use IAM Role (ECS/EC2):**
   - Attach IAM role to ECS task or EC2 instance
   - No AWS credentials needed in code
   - Environment variable: `ENV=production`
   - Environment variable: `PROD_SECRET_ARN=arn:aws:secretsmanager:...`

## Docker Configuration

### Local Development
```yaml
# docker-compose.yml
version: '3.8'
services:
  extractor:
    build: .
    env_file:
      - .env
```

### Development/Production
```yaml
# docker-compose.yml
version: '3.8'
services:
  extractor:
    build: .
    environment:
      - ENV=production
      - PROD_SECRET_ARN=arn:aws:secretsmanager:us-east-1:123456789012:secret:prod/linkedin-extractor
    # IAM role attached via ECS task definition
```

## Configuration Options

### Available Settings

| Setting | Local | Development | Production |
|---------|-------|-------------|------------|
| `LINKEDIN_EMAIL` | .env | Secrets Manager | Secrets Manager |
| `LINKEDIN_PASSWORD` | .env | Secrets Manager | Secrets Manager |
| `BROWSERBASE_API_KEY` | .env | Secrets Manager | Secrets Manager |
| `BROWSERBASE_PROJECT_ID` | .env | Secrets Manager | Secrets Manager |
| `AWS_ACCESS_KEY_ID` | .env | IAM Role | IAM Role |
| `AWS_SECRET_ACCESS_KEY` | .env | IAM Role | IAM Role |
| `AWS_REGION_NAME` | us-east-1 | us-east-1 | us-east-1 |
| `LLM_MODEL` | claude-3-5-sonnet | claude-3-5-sonnet | claude-3-5-sonnet |
| `LLM_TEMPERATURE` | 0.7 | 0.7 | 0.5 |
| `MAX_JOBS_DEFAULT` | 10 | 25 | 50 |
| `LOG_LEVEL` | DEBUG | INFO | WARNING |

### Using Configuration in Code

```python
from config import get_config, get_all_config, get_environment

# Get specific value
api_key = get_config('BROWSERBASE_API_KEY')
max_jobs = get_config('MAX_JOBS_DEFAULT', default=10)

# Get all config
all_config = get_all_config()

# Check environment
env = get_environment()  # Returns: 'local', 'development', or 'production'
```

## Security Best Practices

1. **Never commit `.env` file** - It's in `.gitignore`
2. **Use IAM roles** in dev/prod instead of AWS credentials
3. **Rotate secrets** regularly in AWS Secrets Manager
4. **Use least privilege** IAM policies
5. **Enable CloudTrail** logging for secret access
6. **Use AWS KMS** encryption for secrets

## Troubleshooting

### "Configuration not found"
- Verify `ENV` environment variable is set correctly
- Check `.env` file exists (local) or Secrets Manager ARN is correct (dev/prod)

### "AWS credentials not found"
- **Local**: Add `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` to `.env`
- **Dev/Prod**: Ensure IAM role is attached to ECS task/EC2 instance

### "Secret not found in Secrets Manager"
- Verify secret ARN is correct
- Check IAM permissions include `secretsmanager:GetSecretValue`
- Ensure secret exists in correct region
