# ─────────────────────────────────────────────
# hey-gemma / tests/test_web_manager.py
# Web url/search motoru testleri
# ─────────────────────────────────────────────

import pytest
from unittest.mock import patch
from core.executor.web_manager import WebManager

@pytest.fixture
def web_manager(config_manager):
    return WebManager(config_manager)

@patch("shutil.which")
@patch("subprocess.Popen")
def test_search_youtube_lofi(mock_popen, mock_which, web_manager):
    mock_which.return_value = "test-browser"
    
    res = web_manager.search("youtube", "lofi")
    assert res.success is True
    mock_popen.assert_called_once()
    
    args = mock_popen.call_args[0][0]
    assert args[0] == "test-browser"
    assert "https://www.youtube.com/results?search_query=lofi" in args[1]

@patch("shutil.which")
@patch("subprocess.Popen")
def test_search_unknown_site_fallback(mock_popen, mock_which, web_manager):
    mock_which.return_value = "test-browser"
    
    res = web_manager.search("bilinmeyen_site", "query")
    assert res.success is True
    args = mock_popen.call_args[0][0]
    assert "https://www.google.com/search?q=query" in args[1]

@patch("shutil.which")
@patch("subprocess.Popen")
def test_url_encode(mock_popen, mock_which, web_manager):
    mock_which.return_value = "test-browser"
    res = web_manager.search("google", "yapay zeka")
    assert res.success is True
    args = mock_popen.call_args[0][0]
    # url_encode urllib.parse.quote_plus kullanıyor
    assert "yapay+zeka" in args[1] or "yapay%20zeka" in args[1]
