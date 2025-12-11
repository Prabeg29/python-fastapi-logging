import os

from dotenv import load_dotenv

load_dotenv(verbose=True)


class Settings:
    app_name = os.getenv("APP_NAME", "RIA")

    log_level = os.getenv("LOG_LEVEL", "INFO")

    redis_host = os.getenv("REDIS_HOST", "localhost")


settings = Settings()
