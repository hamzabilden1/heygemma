# ─────────────────────────────────────────────
# hey-gemma / tests/test_app_manager.py
# Uygulama açma motoru testleri
# ─────────────────────────────────────────────

import pytest
from unittest.mock import patch, MagicMock
from core.executor.app_manager import AppManager
from core.nlu.intent_models import Intent, IntentType

@pytest.fixture
def app_manager(config_manager):
    return AppManager(config_manager)

@patch("shutil.which")
@patch("subprocess.Popen")
def test_find_and_open_app_success(mock_popen, mock_which, app_manager):
    path = app_manager.find_app("chrome")
    assert path == "/usr/bin/google-chrome"
    
    res = app_manager.open_app("chrome")
    assert res.success is True
    mock_popen.assert_called_once()
    assert mock_popen.call_args[0][0][0] == "/usr/bin/google-chrome"

@patch("shutil.which")
def test_find_app_unknown(mock_which, app_manager):
    mock_which.return_value = None
    path = app_manager.find_app("bilinmeyen_uygulama")
    assert path is None

@patch("shutil.which")
@patch("subprocess.Popen")
def test_open_app_unknown(mock_popen, mock_which, app_manager):
    mock_which.return_value = None
    res = app_manager.open_app("bilinmeyen")
    assert res.success is False
    assert mock_popen.called is False

@patch("shutil.which")
@patch("subprocess.Popen")
def test_open_multiple(mock_popen, mock_which, app_manager):
    res = app_manager.open_multiple(["chrome", "terminal"])
    assert res.success is True
    assert mock_popen.call_count == 2
