# Hey Gemma — Offline, Privacy-First Desktop Assistant

Hey Gemma, tamamen yerel makinede çalışan (offline) ve kullanıcı gizliliğine %100 saygı duyan sesli bir Linux masaüstü asistanıdır. Gelişmiş bir Natural Language Understanding (NLU) mimarisi kullanarak basit komutları bir milisaniyenin altında çalışan kural tabanlı motoruyla çözer; anlaşılamayan kompleks isteklerde ise gücünü yerel Ollama (Gemma4:e2b) modelinden alır.

## Gereksinimler
- Ubuntu 22.04 veya üzeri (Wayland/X11 uyumlu)
- Python 3.11 veya üzeri
- Çalışan bir mikrofon (PortAudio)
- **Ollama** (Modeli çalıştırmak için)
- En az 8 GB RAM (Önerilen 16 GB, LLM çalıştırabilmek için)

## Kurulum
Kurulum script'i hem gerekli sistem paketlerini hem de sanal ortamınızı hazırlar. Terminalde sadece şu komutu çalıştırmanız yeterlidir:
```bash
bash install.sh
```

## Kullanım Örnekleri
İşte asistanınızı uyandırdıktan ("Hey Gemma" veya "Hey Jarvis") sonra söyleyebileceğiniz komut örnekleri:
1. *"Chrome ve terminali aç"*
2. *"Müziği kapat"*
3. *"Sesi yüzde elli yap"*
4. *"Bilgisayarı sessize al"*
5. *"YouTube'da lofi hip hop aç"*
6. *"İndirilenler klasörüne git"*
7. *"Ekranı kilitle"*
8. *"Parlaklığı biraz artır"*

## Yapılandırma (`config/` Klasörü)
Sistem davranışlarını konfigürasyon dosyalarından özelleştirebilirsiniz:
- **`apps.json`**: Sistemdeki uygulamalarınızın alias (takma ad) ve path (dizin) bilgilerini içerir.
- **`commands.json`**: Kural motorunun regex kurallarını tanımlar.
- **`sites.json`**: Arama yapılabilecek web site kalıplarını barındırır.
- **`settings.json`**: Wake word, NLU threshold (eşik değerleri), LLM modeli, bildirim süresi ve arayüz temasını tutar.

## Kendi Uygulamanızı Ekleme
Bir uygulamayı sisteme tanıtmak isterseniz:
1. Arayüzden (GUI): Uygulamalar sekmesine gelip "Satır Ekle" diyerek kendiniz ekleyebilir veya "Sistemi Tara" butonuyla bilgisayarınızdaki tüm `.desktop` ve binary dosyalarını tarayıp bulabilirsiniz.
2. Dosyadan: `config/apps.json` içerisine `{"spotify": "/usr/bin/spotify"}` şeklinde direkt json objesi ekleyebilirsiniz.

## Katkı Rehberi
Projeye katkıda bulunmak için:
1. `feature/yeni-ozellik` isminde bir branch oluşturun.
2. Yazdığınız kodların test edilebilir olması için CLI test modunu kullanın:
   `python main.py --test-command "yeni komut test"`
3. Değişiklikleri bitirdikten sonra bir Pull Request açın.

## Lisans
Bu proje **MIT Lisansı** ile lisanslanmıştır.
