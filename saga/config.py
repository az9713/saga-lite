# saga/config.py
from pathlib import Path
from typing import Literal
import yaml
from pydantic import BaseModel, field_validator

class LLMConfig(BaseModel):
    provider: str
    model: str

class SAGAConfig(BaseModel):
    mode: Literal["autopilot", "semi-pilot", "co-pilot"] = "autopilot"
    max_iterations: int = 10
    population_size: int = 10
    llm: dict[str, LLMConfig | dict]

    @field_validator("llm", mode="before")
    @classmethod
    def parse_llm_config(cls, v):
        result = {}
        for key, val in v.items():
            if isinstance(val, dict):
                result[key] = LLMConfig(**val)
            else:
                result[key] = val
        return result

    def get_llm_config(self, agent: str) -> LLMConfig:
        """Get LLM config for agent, falling back to default."""
        agents = self.llm.get("agents", {})
        if agent in agents:
            return agents[agent]
        return self.llm["default"]

def load_config(path: Path) -> SAGAConfig:
    """Load configuration from YAML file."""
    with open(path) as f:
        data = yaml.safe_load(f)
    return SAGAConfig(**data)
