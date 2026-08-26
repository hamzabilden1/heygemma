# ─────────────────────────────────────────────
# hey-gemma / utils/helpers.py
# Metin manipülasyonu ve genel amaçlı yardımcı fonksiyonlar
# ─────────────────────────────────────────────

import re
import urllib.parse
from datetime import datetime

def normalize_text(text: str) -> str:
    """
    Metni küçük harfe çevirir, baştaki ve sondaki boşlukları siler,
    birden fazla ardaşık boşluğu tek boşluğa indirir.
    """
    if not text:
        return ""
    text = text.strip().lower()
    return re.sub(r'\s+', ' ', text)

def strip_turkish_suffix(word: str) -> str:
    """
    Türkçe iyelik ve hal eklerini temizler.
    'u, 'ü, 'yu, 'yü, 'i, 'ı, 'yi, 'yı, 'dan, 'den, 'tan, 'ten, 'a, 'e, 'da, 'de, 'ta, 'te
    Örnek: "Chrome'u" -> "chrome", "Google'dan" -> "google"
    Apostrof yoksa kelimeyi olduğu gibi döndür.
    """
    word = word.lower()
    if "'" not in word:
        return word
    
    return word.split("'")[0]

def extract_app_names(text: str) -> list[str]:
    """
    Verilen metinden uygulama isimlerini ayrıştırır.
    "ve", "ile", "and" bağlaçlarına göre böler ve her parçaya strip_turkish_suffix uygular.
    Örnek: "Terminal ve Dosya Yöneticisi'ni aç" -> ["terminal", "dosya yöneticisi"]
    """
    text = normalize_text(text)
    
    # Sonda olabilecek fiilleri temizle
    for verb in [" aç", " başlat", " çalıştır"]:
        if text.endswith(verb):
            text = text[:-len(verb)]
            break
            
    # Bağlaçlara göre böl
    parts = re.split(r'\s+ve\s+|\s+ile\s+|\s+and\s+', text)
    
    result = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
            
        # Parçayı kelimelere ayırıp, sadece son kelimedeki eki temizlemek daha doğru
        # Çünkü "dosya yöneticisi'ni" -> "dosya yöneticisi" olmalı
        words = part.split()
        if words:
            words[-1] = strip_turkish_suffix(words[-1])
            cleaned_part = " ".join(words)
            result.append(cleaned_part)
            
    return result

def url_encode(text: str) -> str:
    """
    Metni URL için güvenli hale getirir (urllib.parse.quote_plus wrapper'ı).
    """
    return urllib.parse.quote_plus(text)

def timestamp_now() -> str:
    """
    ISO 8601 formatında şu anki zamanı döndürür.
    """
    return datetime.now().isoformat()
