# ─────────────────────────────────────────────
# hey-gemma / core/nlu/router.py
# NLU yönlendirici: Kural motoru ve LLM motoru arasında karar verir
# ─────────────────────────────────────────────

import logging
from core.nlu.intent_models import Intent
from core.nlu.rule_engine import RuleEngine
from core.nlu.llm_engine import LLMEngine
from utils.config_manager import ConfigManager
from utils.helpers import normalize_text

logger = logging.getLogger(__name__)

class NLURouter:
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        self.rule_engine = RuleEngine(config_manager)
        self.llm_engine = LLMEngine(config_manager)
        
        settings = self.config.get_settings().get("nlu", {})
        self.threshold = float(settings.get("rule_confidence_threshold", 0.70))

    def route(self, text: str) -> Intent:
        text = normalize_text(text)
        rule_intent = self.rule_engine.match(text)
        
        if rule_intent.confidence >= self.threshold:
            logger.debug(f"Rule confidence: {rule_intent.confidence:.2f} → rule engine used")
            return rule_intent
            
        elif rule_intent.confidence >= 0.40:
            logger.debug(f"Rule confidence: {rule_intent.confidence:.2f} → LLM with hint")
            return self.llm_engine.match(text, hint=rule_intent)
            
        else:
            logger.debug(f"Rule confidence: {rule_intent.confidence:.2f} → LLM only")
            return self.llm_engine.match(text)
