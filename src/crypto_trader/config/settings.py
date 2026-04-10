from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_mode: str = Field(default="mock", alias="LLM_MODE")
    llm_provider: str = Field(default="ollama", alias="LLM_PROVIDER")
    llm_model: str = Field(default="gemma3", alias="LLM_MODEL")
    llm_base_url: str = Field(default="http://127.0.0.1:11434/v1", alias="LLM_BASE_URL")
    llm_api_key: str = Field(default="ollama", alias="LLM_API_KEY")

    trading_mode: str = Field(default="paper", alias="TRADING_MODE")
    binance_enabled: bool = Field(default=False, alias="BINANCE_ENABLED")
    binance_api_key: str = Field(default="", alias="BINANCE_API_KEY")
    binance_api_secret: str = Field(default="", alias="BINANCE_API_SECRET")
    binance_testnet: bool = Field(default=True, alias="BINANCE_TESTNET")

    default_symbols: str = Field(default="BTCUSDT,ETHUSDT,SOLUSDT,BNBUSDT", alias="DEFAULT_SYMBOLS")

    @property
    def symbols(self) -> List[str]:
        return [s.strip() for s in self.default_symbols.split(",") if s.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
