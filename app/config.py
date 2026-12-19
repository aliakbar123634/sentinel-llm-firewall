from pydantic_settings import BaseSettings , SettingsConfigDict


# settings=BaseSettings()

class Settings(BaseSettings):
    API_KEY:str
    GROQ_API_KEY:str
    JUDGE_MODEL:str
    GROUNDED_THRESHOLD:float
    JUDGE_TIMEOUT_SEC:int
    GROQ_RATE_IN_PER_1M:float
    GROQ_RATE_OUT_PER_1M:float

    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        
    )


settings=Settings()

def estimate_cost(t_in, t_out):
    input_cost=(t_in/1000000)*settings.GROQ_RATE_IN_PER_1M
    output_cost=(t_out/1000000)*settings.GROQ_RATE_OUT_PER_1M
    # return round(input_cost+output_cost)
    return round(input_cost + output_cost, 6)

# LLM call here 


