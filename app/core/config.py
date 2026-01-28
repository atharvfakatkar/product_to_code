from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = "AI Product-to-Code Backend"
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/product_to_code"
    
    # API Keys for agents
    # Note: DuckDuckGo search doesn't require an API key (free, unlimited)
    gemini_api_key: str = ""
    
    # LLM Configuration
    # Available models: gemini-2.5-flash, gemini-2.5-pro, gemini-2.0-flash, etc.
    # Use model name without "models/" prefix - it will be added automatically
    gemini_model: str = "gemini-2.5-flash"
    gemini_temperature: float = 0.7

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


