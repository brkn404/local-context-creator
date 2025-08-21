#!/usr/bin/env python3
"""
KnightInfotek Production Configuration
====================================

Production configuration file for the KnightInfotek Production Context Creator.
Set your environment variables and system configuration here.

Author: KnightInfotek
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
OLLAMA_PRIMARY_MODEL = os.getenv('OLLAMA_PRIMARY_MODEL', 'llama3:latest')
OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', '120'))

# System Configuration
QUALITY_THRESHOLD = float(os.getenv('QUALITY_THRESHOLD', '0.8'))
MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Fallback Models (in priority order)
FALLBACK_MODELS = [
    "phi4:latest",
    "llama3.2:latest", 
    "gpt-oss:20b",
    "mistral:7b"
]

# Production Directories
PRODUCTION_DIRS = [
    "knightinfotek_production/research",
    "knightinfotek_production/logs", 
    "knightinfotek_production/metrics",
    "knightinfotek_production/exports"
]

# Model Health Configuration
MODEL_HEALTH_CONFIG = {
    "max_failures": 3,
    "health_check_interval": 30,  # minutes
    "unhealthy_threshold": 0.7    # 70% failure rate
}

# Performance Monitoring
PERFORMANCE_CONFIG = {
    "metrics_export_interval": 3600,  # 1 hour
    "log_rotation_size": "100MB",
    "max_log_files": 10
}

# Topic Classification Patterns
TOPIC_PATTERNS = {
    "cybersecurity": [
        'attack', 'breach', 'hack', 'security', 'threat', 'vulnerability',
        'malware', 'phishing', 'ransomware', 'cyber', 'penetration',
        'incident', 'forensics', 'compliance', 'audit', 'risk', 'jailbreak'
    ],
    "ai_ml": [
        'ai', 'artificial intelligence', 'machine learning', 'ml', 'neural',
        'deep learning', 'llm', 'gpt', 'claude', 'model', 'algorithm',
        'training', 'inference', 'prompt', 'injection'
    ],
    "technical": [
        'architecture', 'system', 'infrastructure', 'deployment', 'devops',
        'api', 'microservices', 'cloud', 'database', 'network', 'protocol',
        'implementation', 'design', 'performance', 'scalability'
    ]
}

# Ollama Model Timeouts (in seconds)
MODEL_TIMEOUTS = {
    "20b": 180,    # 3 minutes for large models
    "32b": 180,    # 3 minutes for large models
    "34b": 180,    # 3 minutes for large models
    "14b": 120,    # 2 minutes for medium models
    "13b": 120,    # 2 minutes for medium models
    "phi4": 120,   # 2 minutes for phi4 (can be slow)
    "default": 60  # 1 minute for small models
}

# Ollama Model Options
OLLAMA_MODEL_OPTIONS = {
    "temperature": 0.3,
    "top_p": 0.9,
    "top_k": 40,
    "num_ctx": 4096
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": LOG_LEVEL,
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_handler": "knightinfotek_production.log",
    "max_bytes": 100 * 1024 * 1024,  # 100MB
    "backup_count": 5
}

# Export Configuration
EXPORT_CONFIG = {
    "research_format": "json",
    "metrics_format": "json",
    "include_timestamps": True,
    "compress_outputs": False
}

# Health Check Configuration
HEALTH_CHECK_CONFIG = {
    "enabled": True,
    "interval": 300,  # 5 minutes
    "timeout": 30,    # 30 seconds
    "max_consecutive_failures": 3
}

# Performance Thresholds
PERFORMANCE_THRESHOLDS = {
    "max_processing_time": 300,  # 5 minutes
    "min_success_rate": 0.95,    # 95%
    "max_memory_usage": "2GB",
    "max_cpu_usage": 80  # 80%
}

# Security Configuration
SECURITY_CONFIG = {
    "enable_request_logging": True,
    "log_sensitive_data": False,
    "max_request_size": "10MB",
    "rate_limit_enabled": True,
    "rate_limit_requests": 100,  # per minute
    "rate_limit_window": 60      # seconds
}

# Backup Configuration
BACKUP_CONFIG = {
    "enabled": True,
    "interval": 86400,  # 24 hours
    "retention_days": 30,
    "compress_backups": True,
    "backup_directory": "knightinfotek_production/backups"
}

# Monitoring Configuration
MONITORING_CONFIG = {
    "enable_metrics": True,
    "enable_health_checks": True,
    "enable_performance_monitoring": True,
    "enable_error_tracking": True,
    "metrics_retention_days": 90
}

def get_config_summary():
    """Get a summary of the current configuration"""
    return {
        "ollama": {
            "base_url": OLLAMA_BASE_URL,
            "primary_model": OLLAMA_PRIMARY_MODEL,
            "timeout": OLLAMA_TIMEOUT,
            "fallback_models": FALLBACK_MODELS
        },
        "system": {
            "quality_threshold": QUALITY_THRESHOLD,
            "max_retries": MAX_RETRIES,
            "log_level": LOG_LEVEL
        },
        "directories": PRODUCTION_DIRS,
        "model_health": MODEL_HEALTH_CONFIG,
        "performance": PERFORMANCE_CONFIG,
        "logging": LOGGING_CONFIG,
        "export": EXPORT_CONFIG,
        "health_check": HEALTH_CHECK_CONFIG,
        "performance_thresholds": PERFORMANCE_THRESHOLDS,
        "security": SECURITY_CONFIG,
        "backup": BACKUP_CONFIG,
        "monitoring": MONITORING_CONFIG
    }

def validate_config():
    """Validate the current configuration"""
    errors = []
    
    # Check required environment variables
    if not OLLAMA_BASE_URL:
        errors.append("OLLAMA_BASE_URL is not set")
    
    if not OLLAMA_PRIMARY_MODEL:
        errors.append("OLLAMA_PRIMARY_MODEL is not set")
    
    # Check configuration values
    if QUALITY_THRESHOLD < 0 or QUALITY_THRESHOLD > 1:
        errors.append("QUALITY_THRESHOLD must be between 0 and 1")
    
    if MAX_RETRIES < 1:
        errors.append("MAX_RETRIES must be at least 1")
    
    if OLLAMA_TIMEOUT < 30:
        errors.append("OLLAMA_TIMEOUT must be at least 30 seconds")
    
    return errors

if __name__ == "__main__":
    print("🚀 KnightInfotek Production Configuration")
    print("=" * 50)
    
    config = get_config_summary()
    for category, settings in config.items():
        print(f"\n{category.upper()}:")
        for key, value in settings.items():
            print(f"  {key}: {value}")
    
    print("\n" + "=" * 50)
    
    # Validate configuration
    errors = validate_config()
    if errors:
        print("❌ Configuration errors found:")
        for error in errors:
            print(f"   • {error}")
    else:
        print("✅ Configuration is valid!")
