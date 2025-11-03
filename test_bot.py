#!/usr/bin/env python3
"""
Web3 Twitter Bot Test Script
Bu script botun temel fonksiyonlarını test eder
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from research_module import Web3ProjectResearcher
from image_generator import ImageGenerator
from twitter_bot import TwitterBot
import config

def test_research_module():
    """Araştırma modülünü test eder"""
    print("=== Araştırma Modülü Testi ===")
    
    researcher = Web3ProjectResearcher()
    
    try:
        # Proje verilerini al
        data = researcher.get_project_data()
        print(f"Proje: {data['name']}")
        print(f"Website: {data['website']}")
        
        # Tweet içeriği oluştur
        tweet_result = researcher.research_and_generate_tweet()
        print(f"Tweet İçeriği: {tweet_result['content']}")
        print(f"Tweet Uzunluğu: {len(tweet_result['content'])} karakter")
        
        print("✓ Araştırma modülü başarılı")
        return True
        
    except Exception as e:
        print(f"✗ Araştırma modülü hatası: {e}")
        return False

def test_image_generator():
    """Görsel üreticisini test eder"""
    print("\n=== Görsel Üretici Testi ===")
    
    image_gen = ImageGenerator()
    
    try:
        # Test verisi
        test_data = {
            'name': config.PROJECT_NAME,
            'price_data': {
                'idos-network': {
                    'usd': 0.1234,
                    'usd_24h_change': 5.67
                }
            },
            'technical_data': {
                'stars': 150,
                'forks': 25,
                'language': 'Python'
            }
        }
        
        test_tweet = f"{config.PROJECT_NAME} test tweet içeriği"
        
        # Infografik oluştur
        image = image_gen.create_infographic(test_data, test_tweet)
        
        # Görseli kaydet
        image_path = image_gen.save_image(image, "test_infographic.png")
        print(f"Test görseli oluşturuldu: {image_path}")
        
        print("✓ Görsel üretici başarılı")
        return True
        
    except Exception as e:
        print(f"✗ Görsel üretici hatası: {e}")
        return False

def test_twitter_bot():
    """Twitter bot'unu test eder"""
    print("\n=== Twitter Bot Testi ===")
    
    twitter_bot = TwitterBot()
    
    try:
        # API bağlantısını test et
        account_info = twitter_bot.get_account_info()
        
        if account_info:
            print(f"Twitter hesabı: @{account_info['screen_name']}")
            print(f"Takipçi sayısı: {account_info['followers_count']}")
            print(f"Tweet sayısı: {account_info['statuses_count']}")
            print("✓ Twitter API bağlantısı başarılı")
            return True
        else:
            print("✗ Twitter API bağlantısı başarısız")
            return False
            
    except Exception as e:
        print(f"✗ Twitter bot hatası: {e}")
        return False

def test_configuration():
    """Konfigürasyonu test eder"""
    print("\n=== Konfigürasyon Testi ===")
    
    try:
        print(f"Proje Adı: {config.PROJECT_NAME}")
        print(f"Günlük Tweet Hedefi: {config.TWEETS_PER_DAY}")
        print(f"Tweet Aralığı: {config.TWEET_INTERVAL_MINUTES} dakika")
        print(f"Resmi Dil: {config.FORMAL_TONE}")
        print(f"Emoji Kullanımı: {config.USE_EMOJIS}")
        
        # API anahtarlarını kontrol et
        api_keys = [
            config.TWITTER_API_KEY,
            config.TWITTER_API_SECRET,
            config.TWITTER_ACCESS_TOKEN,
            config.TWITTER_ACCESS_TOKEN_SECRET
        ]
        
        missing_keys = [key for key in api_keys if key == "your_api_key_here"]
        
        if missing_keys:
            print(f"✗ Eksik API anahtarları: {len(missing_keys)} adet")
            print("config.py dosyasını düzenleyin!")
            return False
        else:
            print("✓ Tüm API anahtarları ayarlanmış")
            return True
            
    except Exception as e:
        print(f"✗ Konfigürasyon hatası: {e}")
        return False

def run_full_test():
    """Tam test çalıştırır"""
    print("Web3 Twitter Bot - Test Başlatılıyor...")
    print("=" * 50)
    
    tests = [
        ("Konfigürasyon", test_configuration),
        ("Araştırma Modülü", test_research_module),
        ("Görsel Üretici", test_image_generator),
        ("Twitter Bot", test_twitter_bot)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} testi çalıştırılamadı: {e}")
            results.append((test_name, False))
    
    # Sonuçları özetle
    print("\n" + "=" * 50)
    print("TEST SONUÇLARI:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✓ BAŞARILI" if result else "✗ BAŞARISIZ"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nToplam: {passed}/{total} test başarılı")
    
    if passed == total:
        print("\n🎉 Tüm testler başarılı! Bot kullanıma hazır.")
        return True
    else:
        print(f"\n⚠️  {total - passed} test başarısız. Lütfen hataları düzeltin.")
        return False

if __name__ == "__main__":
    run_full_test()
