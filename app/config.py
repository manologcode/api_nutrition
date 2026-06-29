from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    db_user: str = "nutricion_user"
    db_password: str = "nutricion_password_123"
    db_host: str = "postgres"
    db_port: int = 5432
    db_name: str = "nutricion_db"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False
    
    # Embeddings (Ollama)
    ollama_host: str = "http://192.168.1.69:11434"
    ollama_model: str = "nomic-embed-text"
    batch_size: int = 32
    
    # Admin Authentication
    admin_username: str = "admin"
    admin_password: str = "admin123"
    secret_key: str = "your-secret-key-change-in-production"
    
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
