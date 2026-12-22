from pydantic import BaseModel


class Settings(BaseModel):
    application_name: str = "AI Governance & Risk Management Platform"
    version: str = "1.0.0"
    environment: str = "development"
    risk_threshold_high: int = 70
    risk_threshold_medium: int = 40


settings = Settings()
