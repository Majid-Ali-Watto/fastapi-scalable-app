import os


class Settings:
    APP_NAME: str = "fastapi-scalable-service"
    ENVIRONMENT: str = os.getenv("APP_ENV", "development")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_TO_LOGSTASH: bool = os.getenv("LOG_TO_LOGSTASH", "false").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    LOGSTASH_HOST: str = os.getenv("LOGSTASH_HOST", "logstash")
    LOGSTASH_PORT: int = int(os.getenv("LOGSTASH_PORT", "5000"))


settings = Settings()
