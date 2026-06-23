import json
import os
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

class StdioServerConfig(BaseModel):
    command: str
    args: List[str] = Field(default_factory=list)
    env: Optional[Dict[str, str]] = None

class SseServerConfig(BaseModel):
    url: str

class ServerConfig(BaseModel):
    # Support either stdio (command + args) or SSE (url)
    command: Optional[str] = None
    args: Optional[List[str]] = None
    env: Optional[Dict[str, str]] = None
    url: Optional[str] = None

    @property
    def is_stdio(self) -> bool:
        return self.command is not None

    @property
    def is_sse(self) -> bool:
        return self.url is not None

class McpConfig(BaseModel):
    mcpServers: Dict[str, ServerConfig] = Field(default_factory=dict)

class Settings(BaseSettings):
    api_key: Optional[str] = Field(default=None, validation_alias="API_KEY")
    config_file: str = Field(default="mcp-config.json", validation_alias="CONFIG_FILE")
    host: str = Field(default="127.0.0.1", validation_alias="HOST")
    port: int = Field(default=8000, validation_alias="PORT")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

def load_mcp_config() -> McpConfig:
    if not os.path.exists(settings.config_file):
        # Return empty config if not found, or we can create a default one
        return McpConfig()
    
    with open(settings.config_file, "r") as f:
        data = json.load(f)
        return McpConfig.model_validate(data)
