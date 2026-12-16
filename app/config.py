from pydantic_settings import BaseSettings , SettingsConfigDict


# settings=BaseSettings()

class Settings(BaseSettings):
    API_KEY:str
    GROQ_API_KEY:str
    JUDGE_MODEL:str
    GROUNDED_THRESHOLD:float
    JUDGE_TIMEOUT_SEC:int
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        
    )


settings=Settings()

# LLM call here 


