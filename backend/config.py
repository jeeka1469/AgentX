from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    GROQ_API_KEY: str = ""
    GROQ_MODEL_PLANNER: str = "llama-3.3-70b-versatile"
    GROQ_MODEL_CRITIC: str = "llama-3.1-8b-instant"
    
    TAVILY_API_KEY: str = ""
    
    POSTGRES_DSN: str = "postgresql+psycopg://postgres:postgres@localhost:5432/agentdb"
    REDIS_URL: str = "redis://localhost:6379"
    
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4317"
    LOG_LEVEL: str = "INFO"
    
    MAX_AGENT_ITERATIONS: int = 3
    TASK_TIMEOUT_SECONDS: int = 120

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
