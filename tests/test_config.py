# tests/test_config.py
import pytest
from pathlib import Path
from saga.config import SAGAConfig, load_config

def test_config_model():
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=10,
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )
    assert config.mode == "autopilot"
    assert config.max_iterations == 10

def test_config_mode_validation():
    with pytest.raises(ValueError):
        SAGAConfig(
            mode="invalid",
            llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
        )

def test_load_config_from_yaml(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text("""
mode: semi-pilot
max_iterations: 5
llm:
  default:
    provider: anthropic
    model: claude-sonnet-4-20250514
""")
    config = load_config(config_file)
    assert config.mode == "semi-pilot"
    assert config.max_iterations == 5
