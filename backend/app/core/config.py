from pydantic import BaseSettings, Field, ValidationError


class Settings(BaseSettings):
    app_name: str = Field(..., env="APP_NAME")
    env: str = Field(..., env="ENV")
    debug: bool = Field(False, env="DEBUG")

    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8000, env="PORT")

    postgres_host: str = Field(..., env="POSTGRES_HOST")
    postgres_port: int = Field(..., env="POSTGRES_PORT")
    postgres_db: str = Field(..., env="POSTGRES_DB")
    postgres_user: str = Field(..., env="POSTGRES_USER")
    postgres_password: str = Field(..., env="POSTGRES_PASSWORD")

    log_level: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        case_sensitive = True


try:
    settings = Settings()
except ValidationError as e:
    raise RuntimeError(f"Invalid environment configuration:\n{e}")
