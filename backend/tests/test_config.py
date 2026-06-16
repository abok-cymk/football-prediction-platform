from core.utils.config import get_settings

def test_config_model_dir():
    s = get_settings()
    assert s.model_dir == "models"