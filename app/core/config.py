from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Multi-Agent AI Research Assistant"
    app_version: str = "0.1.0"
    llm_provider: str = "ollama"
    llm_base_url: str = "http://host.docker.internal:11434"
    # Default to the llama3.2 local model per user's request
    llm_model: str = "llama3.2"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
