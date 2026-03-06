"""Configuration management for LinkedIn Job Extractor Agent."""

import os
import json
import boto3
from botocore.exceptions import ClientError
from typing import Dict, Any, Optional

# Determine environment
env = os.environ.get('ENV', 'local')

# 1. Define base configurations common to all environments
base_config = {
    'AWS_REGION_NAME': 'us-east-1',
    'LLM_MODEL': 'bedrock/anthropic.claude-3-5-sonnet-20241022-v2:0',
    'LLM_TEMPERATURE': 0.2,
    'LLM_MAX_TOKENS': 8192,
    'DEFAULT_JOB_TYPE': 'Full-time',
    'DEFAULT_WORKPLACE_TYPE': 'Remote',
    # Transformer sub-agent model — Claude 3.5 Haiku: fast, low-cost, precise JSON extraction.
    'TRANSFORMER_LLM_MODEL': 'bedrock/anthropic.claude-3-5-haiku-20241022-v1:0',
    'TRANSFORMER_LLM_TEMPERATURE': 0.1,
    'TRANSFORMER_LLM_MAX_TOKENS': 1024,
    'LOG_LEVEL': 'INFO'
}

# 2. Environment specific overrides
local_config = {
    'LINKEDIN_EMAIL': os.getenv('LINKEDIN_EMAIL', ''),
    'LINKEDIN_PASSWORD': os.getenv('LINKEDIN_PASSWORD', ''),
    'BROWSERBASE_API_KEY': os.getenv('BROWSERBASE_API_KEY', ''),
    'BROWSERBASE_PROJECT_ID': os.getenv('BROWSERBASE_PROJECT_ID', ''),
    'AWS_ACCESS_KEY_ID': os.getenv('AWS_ACCESS_KEY_ID', ''),
    'AWS_SECRET_ACCESS_KEY': os.getenv('AWS_SECRET_ACCESS_KEY', ''),
    'MAX_JOBS_DEFAULT': 10,
    'LOG_LEVEL': 'DEBUG',
}

# Keys expected to exist in the AWS Secrets Manager secret JSON
SECRET_KEYS = [
    'LINKEDIN_EMAIL',
    'LINKEDIN_PASSWORD',
    'BROWSERBASE_API_KEY',
    'BROWSERBASE_PROJECT_ID',
    'AWS_ACCESS_KEY_ID',
    'AWS_SECRET_ACCESS_KEY',
]

def get_secret(secret_arn: str) -> Dict[str, Any]:
    """
    Retrieve and extract known secret keys from AWS Secrets Manager.
    
    Args:
        secret_arn: The ARN of the secret to retrieve
        
    Returns:
        dict: A dictionary containing only the known SECRET_KEYS values
    """
    if not secret_arn:
        return {}
    
    # boto3.client handles credentials automatically via IAM role in dev/prod
    # region_name is explicitly set to ensure we look in the right region
    try:
        client = boto3.client(
            service_name='secretsmanager', 
            region_name=os.getenv('AWS_REGION_NAME', 'us-east-1')
        )
        
        response = client.get_secret_value(SecretId=secret_arn)
        if 'SecretString' not in response:
            print(f"Secret {secret_arn} does not contain a SecretString value")
            return {}
        
        raw_secret: Dict[str, Any] = json.loads(response['SecretString'])
        
        # Extract only the known keys, warn on any that are missing
        resolved: Dict[str, Any] = {}
        for key in SECRET_KEYS:
            if key in raw_secret:
                resolved[key] = raw_secret[key]
            else:
                print(f"Warning: Expected secret key '{key}' not found in secret {secret_arn}")
        
        return resolved
    except ClientError as e:
        print(f"AWS ClientError retrieving secret {secret_arn}: {e.response['Error']['Code']} - {e}")
        return {}
    except Exception as e:
        print(f"Error retrieving secret {secret_arn}: {e}")
        return {}

# 3. Cache for loaded configuration
_config_cache: Optional[Dict[str, Any]] = None

def load_config() -> Dict[str, Any]:
    """
    Loads and merges configuration based on environment.
    This effectively implements Lazy Loading.
    """
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    # Start with base config
    final_config = base_config.copy()

    if env == 'local':
        final_config.update(local_config)
    else:
        # Development or Production: fetch credentials from AWS Secrets Manager
        if env == 'development':
            final_config.update({
                'MAX_JOBS_DEFAULT': 10,
                'LOG_LEVEL': 'INFO'
            })
            secret_arn = os.environ.get('DEV_SECRET_ARN')
        else:  # production
            final_config.update({
                'LLM_TEMPERATURE': 0.2,
                'MAX_JOBS_DEFAULT': 10,
                'LOG_LEVEL': 'WARNING'
            })
            secret_arn = os.environ.get('PROD_SECRET_ARN')

        if not secret_arn:
            raise EnvironmentError(
                f"No secret ARN configured for environment '{env}'. "
                f"Set DEV_SECRET_ARN or PROD_SECRET_ARN environment variable."
            )

        secrets = get_secret(secret_arn)
        if not secrets:
            raise RuntimeError(
                f"Failed to load secrets from Secrets Manager for environment '{env}'. "
                f"Check ARN and IAM permissions."
            )

        # Update config with the resolved secret keys
        final_config.update(secrets)

    _config_cache = final_config
    return final_config


def get_config(key: str, default: Optional[Any] = None) -> Any:
    """
    Get configuration value by key.
    
    Args:
        key: Configuration key to retrieve
        default: Default value if key not found
        
    Returns:
        Configuration value
    """
    return load_config().get(key, default)


def get_all_config() -> Dict[str, Any]:
    """
    Get all configuration values for current environment.
    
    Returns:
        Complete configuration dictionary
    """
    return load_config().copy()


def get_environment() -> str:
    """
    Get current environment name.
    
    Returns:
        Environment name (local, development, production)
    """
    return env
