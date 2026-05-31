from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "cerbere-agent"
    app_version: str = "0.1.0"

    demo_mode: bool = True

    cerbere_api_url: str = "http://localhost:5000"
    cerbere_jwt_token: str = ""

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"
    anthropic_routing_model: str = "claude-haiku-4-5-20251001"

    chroma_persist_dir: str = "./data/chroma_db"
    embedding_model: str = "all-MiniLM-L6-v2"
    chunk_size: int = 800
    chunk_overlap: int = 150
    max_file_size_mb: int = 10

    rag_max_distance: float = 0.65
    rag_default_top_k: int = 5

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
