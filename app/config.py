from pydantic_settings import BaseSettings , SettingsConfigDict

# settings=BaseSettings()

class Settings(BaseSettings):
    API_KEY:str
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings=Settings()


