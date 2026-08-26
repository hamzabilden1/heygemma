# ─────────────────────────────────────────────
# hey-gemma / core/nlu/rule_engine.py
# Regex ve fuzzy matching tabanlı kural motoru
# ─────────────────────────────────────────────

import re
from rapidfuzz import process, fuzz

from core.nlu.intent_models import Intent, IntentType
from utils.config_manager import ConfigManager
from utils.helpers import normalize_text, extract_app_names, strip_turkish_suffix

class RuleEngine:
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        
    def _fuzzy_match_app(self, app_name: str) -> str:
        """Uygulama ismini apps.json içindeki anahtarlarla fuzzy match yapar."""
        apps = self.config.get_apps()
        if not apps:
            return app_name
            
        choices = list(apps.keys())
        # process.extractOne returns (match, score, index)
        result = process.extractOne(app_name, choices, scorer=fuzz.token_sort_ratio)
        if result:
            best_match, score, _ = result
            if score >= 80:
                return best_match
        return app_name

    def match(self, text: str) -> Intent:
        original_text = text
        text = normalize_text(text)
        
        # 1. OPEN_APP
        # Örnek: "Chrome'u aç", "Terminal ve VS Code'u aç"
        m_open_tr = re.match(r"(.+?)(?:'[^ ]+)?\s*(?:uygulamasını|programını|'[a-züçşğıö]+)?\s*aç$", text)
        m_open_en = re.match(r"open\s+(.+)", text)
        m_open = m_open_tr or m_open_en
        if m_open:
            app_str = m_open.group(1)
            # "ve", "ile", "and" içeriyorsa çoklu uygulama açma isteği olabilir
            if any(conj in app_str for conj in [" ve ", " ile ", " and "]):
                app_names = extract_app_names(app_str)
            else:
                app_names = [strip_turkish_suffix(app_str.strip())]
                
            # Fuzzy match
            matched_apps = [self._fuzzy_match_app(app) for app in app_names if app]
            
            if matched_apps:
                return Intent(
                    type=IntentType.OPEN_APP,
                    slots={"apps": matched_apps},
                    confidence=0.95,
                    engine="rule",
                    raw_text=original_text
                )

        # 2. CLOSE_APP
        # Örnek: "Chrome'u kapat", "close terminal"
        m_close_tr = re.match(r"(.+?)(?:'[^ ]+)?\s*(?:kapat|kapat$)", text)
        m_close_en = re.match(r"close\s+(.+)", text)
        m_close = m_close_tr or m_close_en
        if m_close:
            app_str = m_close.group(1)
            app_name = strip_turkish_suffix(app_str.strip())
            matched_app = self._fuzzy_match_app(app_name)
            
            return Intent(
                type=IntentType.CLOSE_APP,
                slots={"apps": [matched_app]},
                confidence=0.95,
                engine="rule",
                raw_text=original_text
            )

        # 3. WEB_SEARCH
        # Örnek: "Google'dan yapay zeka aramasını yap", "search lofi on youtube"
        m_search_tr = re.match(r"(.+?)'?(?:dan|den|tan|ten)?\s+(.+?)\s+aramasını?\s+yap", text)
        m_search_en = re.match(r"search\s+(.+?)\s+(?:on|in)\s+(.+)", text)
        if m_search_tr:
            site = m_search_tr.group(1).strip()
            query = m_search_tr.group(2).strip()
            return Intent(
                type=IntentType.WEB_SEARCH,
                slots={"site": strip_turkish_suffix(site), "query": query},
                confidence=0.90,
                engine="rule",
                raw_text=original_text
            )
        elif m_search_en:
            query = m_search_en.group(1).strip()
            site = m_search_en.group(2).strip()
            return Intent(
                type=IntentType.WEB_SEARCH,
                slots={"site": site, "query": query},
                confidence=0.90,
                engine="rule",
                raw_text=original_text
            )

        # 4. OPEN_FOLDER
        # Örnek: "İndirilenler klasörünü aç", "open downloads folder"
        m_folder_tr = re.match(r"(.+?)\s+klasörünü?\s+aç", text)
        m_folder_en = re.match(r"open\s+(.+?)\s+folder", text)
        m_folder = m_folder_tr or m_folder_en
        if m_folder:
            folder_name = strip_turkish_suffix(m_folder.group(1).strip())
            return Intent(
                type=IntentType.OPEN_FOLDER,
                slots={"folder": folder_name},
                confidence=0.90,
                engine="rule",
                raw_text=original_text
            )

        # 5. SYSTEM_VOLUME
        # Örnek: "sesi kapat", "sesi yüzde 50'ye ayarla", "volume up"
        m_vol_tr = re.search(r"ses(?:i)?\s+(kapat|aç|artır|azalt|yükselt|indir|(\d+)(?:'e|'a)?(?:\s*(?:yüzde|%)?\s*(\d+))?)", text)
        m_vol_en = re.search(r"(?:volume|sound)\s+(mute|unmute|up|down|set\s+to\s+(\d+))", text)
        if m_vol_tr:
            action_group = m_vol_tr.group(1)
            if "kapat" in action_group:
                action, value = "mute", None
            elif "aç" in action_group:
                action, value = "unmute", None
            elif "artır" in action_group or "yükselt" in action_group:
                action, value = "up", None
            elif "azalt" in action_group or "indir" in action_group:
                action, value = "down", None
            else:
                digits = re.search(r'\d+', action_group)
                if digits:
                    action, value = "set", int(digits.group())
                else:
                    action, value = "unknown", None
                    
            if action != "unknown":
                return Intent(
                    type=IntentType.SYSTEM_VOLUME,
                    slots={"action": action, "value": value},
                    confidence=0.92,
                    engine="rule",
                    raw_text=original_text
                )
        elif m_vol_en:
            action_group = m_vol_en.group(1)
            num = m_vol_en.group(2)
            if action_group == "mute":
                action, value = "mute", None
            elif action_group == "unmute":
                action, value = "unmute", None
            elif action_group == "up":
                action, value = "up", None
            elif action_group == "down":
                action, value = "down", None
            elif num:
                action, value = "set", int(num)
            else:
                action, value = "unknown", None
                
            if action != "unknown":
                return Intent(
                    type=IntentType.SYSTEM_VOLUME,
                    slots={"action": action, "value": value},
                    confidence=0.92,
                    engine="rule",
                    raw_text=original_text
                )

        # 6. SYSTEM_BRIGHTNESS
        # Örnek: "parlaklığı artır", "parlaklığı 75'e ayarla", "brightness down"
        m_bright_tr = re.search(r"parlaklığı?\s*(artır|azalt|(\d+)(?:'e|'a)?)", text)
        m_bright_en = re.search(r"brightness\s+(up|down|set\s+to\s+(\d+))", text)
        if m_bright_tr:
            action_group = m_bright_tr.group(1)
            if "artır" in action_group:
                action, value = "up", None
            elif "azalt" in action_group:
                action, value = "down", None
            else:
                digits = re.search(r'\d+', action_group)
                if digits:
                    action, value = "set", int(digits.group())
                else:
                    action, value = "unknown", None
                    
            if action != "unknown":
                return Intent(
                    type=IntentType.SYSTEM_BRIGHTNESS,
                    slots={"action": action, "value": value},
                    confidence=0.92,
                    engine="rule",
                    raw_text=original_text
                )
        elif m_bright_en:
            action_group = m_bright_en.group(1)
            num = m_bright_en.group(2)
            if action_group == "up":
                action, value = "up", None
            elif action_group == "down":
                action, value = "down", None
            elif num:
                action, value = "set", int(num)
            else:
                action, value = "unknown", None
                
            if action != "unknown":
                return Intent(
                    type=IntentType.SYSTEM_BRIGHTNESS,
                    slots={"action": action, "value": value},
                    confidence=0.92,
                    engine="rule",
                    raw_text=original_text
                )

        # 7. LOCK_SCREEN
        # Örnek: "ekranı kilitle", "lock screen"
        if re.search(r"ekranı?\s+kilitle|oturumu?\s+kilitle", text) or re.search(r"lock\s+(?:screen|computer)", text):
            return Intent(
                type=IntentType.LOCK_SCREEN,
                slots={},
                confidence=0.95,
                engine="rule",
                raw_text=original_text
            )

        # Eşleşme yoksa UNKNOWN döner
        return Intent(
            type=IntentType.UNKNOWN,
            slots={},
            confidence=0.0,
            engine="rule",
            raw_text=original_text
        )
