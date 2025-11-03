import schedule
import time
import os
import logging
from datetime import datetime, timedelta
import config
from research_module import Web3ProjectResearcher
from image_generator import ImageGenerator
from twitter_bot import TwitterBot

class Web3TwitterBot:
    def __init__(self):
        self.researcher = Web3ProjectResearcher()
        self.image_generator = ImageGenerator()
        self.twitter_bot = TwitterBot()
        
        # Logging ayarları
        self.setup_logging()
        
        # Tweet sayacı
        self.tweets_sent_today = 0
        self.last_reset_date = datetime.now().date()
        
        # Bot durumu
        self.is_running = False
        self.last_tweet_time = None
        
    def setup_logging(self):
        """Logging ayarlarını yapar"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def reset_daily_counter(self):
        """Günlük tweet sayacını sıfırlar"""
        current_date = datetime.now().date()
        if current_date != self.last_reset_date:
            self.tweets_sent_today = 0
            self.last_reset_date = current_date
            self.logger.info("Günlük tweet sayacı sıfırlandı")
    
    def can_send_tweet(self):
        """Tweet gönderebilir mi kontrol eder"""
        self.reset_daily_counter()
        
        # Günlük limit kontrolü
        if self.tweets_sent_today >= config.TWEETS_PER_DAY:
            self.logger.info(f"Günlük tweet limiti aşıldı ({config.TWEETS_PER_DAY})")
            return False
        
        # Rate limit kontrolü
        if self.twitter_bot.is_rate_limited():
            self.logger.info("Rate limit aktif, tweet gönderilemiyor")
            return False
        
        # Son tweet'ten yeterli süre geçmiş mi
        if self.last_tweet_time:
            time_diff = datetime.now() - self.last_tweet_time
            if time_diff.total_seconds() < config.TWEET_INTERVAL_MINUTES * 60:
                remaining_minutes = (config.TWEET_INTERVAL_MINUTES * 60 - time_diff.total_seconds()) / 60
                self.logger.info(f"Son tweet'ten {remaining_minutes:.1f} dakika daha beklenmeli")
                return False
        
        return True
    
    def create_and_post_tweet(self):
        """Tweet oluşturur ve gönderir"""
        try:
            if not self.can_send_tweet():
                return False
            
            self.logger.info("Yeni tweet oluşturuluyor...")
            
            # Araştırma yap ve tweet içeriği oluştur
            research_result = self.researcher.research_and_generate_tweet()
            tweet_content = research_result['content']
            project_data = research_result['data']
            
            self.logger.info(f"Tweet içeriği: {tweet_content}")
            
            # Görsel oluştur
            image = self.image_generator.create_infographic(project_data, tweet_content)
            
            # Görseli kaydet
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_filename = f"tweet_{timestamp}.png"
            image_path = self.image_generator.save_image(image, image_filename)
            
            self.logger.info(f"Görsel oluşturuldu: {image_path}")
            
            # Tweet gönder
            success = self.twitter_bot.post_tweet_with_media(tweet_content, image_path)
            
            if success:
                self.tweets_sent_today += 1
                self.last_tweet_time = datetime.now()
                
                self.logger.info(f"Tweet başarıyla gönderildi! (Günlük: {self.tweets_sent_today}/{config.TWEETS_PER_DAY})")
                
                # Geçici dosyaları temizle
                self.image_generator.cleanup_temp_files()
                
                return True
            else:
                self.logger.error("Tweet gönderilemedi!")
                return False
                
        except Exception as e:
            self.logger.error(f"Tweet oluşturma/gönderme hatası: {e}")
            return False
    
    def run_single_tweet(self):
        """Tek bir tweet gönderir"""
        return self.create_and_post_tweet()
    
    def start_scheduler(self):
        """Scheduler'ı başlatır"""
        self.logger.info("Bot scheduler başlatılıyor...")
        
        # Günlük tweet programı
        schedule.every(config.TWEET_INTERVAL_MINUTES).minutes.do(self.create_and_post_tweet)
        
        # Saatlik sistem kontrolü
        schedule.every().hour.do(self.system_check)
        
        # Günlük rapor
        schedule.every().day.at("23:59").do(self.daily_report)
        
        self.is_running = True
        self.logger.info(f"Bot başlatıldı - Her {config.TWEET_INTERVAL_MINUTES} dakikada tweet gönderilecek")
        
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(60)  # 1 dakika bekle
            except KeyboardInterrupt:
                self.logger.info("Bot durduruldu (Ctrl+C)")
                self.stop_bot()
                break
            except Exception as e:
                self.logger.error(f"Scheduler hatası: {e}")
                time.sleep(300)  # 5 dakika bekle ve tekrar dene
    
    def stop_bot(self):
        """Botu durdurur"""
        self.is_running = False
        self.logger.info("Bot durduruldu")
    
    def system_check(self):
        """Sistem durumunu kontrol eder"""
        try:
            # Twitter API bağlantısı kontrolü
            account_info = self.twitter_bot.get_account_info()
            if account_info:
                self.logger.info(f"Sistem kontrolü - Takipçi: {account_info['followers_count']}, Tweet: {account_info['statuses_count']}")
            else:
                self.logger.warning("Twitter API bağlantısı sorunu!")
            
            # Disk alanı kontrolü
            disk_usage = self.get_disk_usage()
            if disk_usage > 90:
                self.logger.warning(f"Disk alanı kritik: %{disk_usage}")
            
            # Log dosyası boyutu kontrolü
            log_size = os.path.getsize('bot.log') / (1024 * 1024)  # MB
            if log_size > 100:
                self.logger.warning(f"Log dosyası çok büyük: {log_size:.1f}MB")
                
        except Exception as e:
            self.logger.error(f"Sistem kontrolü hatası: {e}")
    
    def get_disk_usage(self):
        """Disk kullanım yüzdesini alır"""
        try:
            statvfs = os.statvfs('.')
            free_space = statvfs.f_frsize * statvfs.f_available
            total_space = statvfs.f_frsize * statvfs.f_blocks
            used_percentage = ((total_space - free_space) / total_space) * 100
            return used_percentage
        except:
            return 0
    
    def daily_report(self):
        """Günlük rapor oluşturur"""
        try:
            report = f"""
=== GÜNLÜK BOT RAPORU ===
Tarih: {datetime.now().strftime('%Y-%m-%d')}
Gönderilen Tweet Sayısı: {self.tweets_sent_today}
Hedef Tweet Sayısı: {config.TWEETS_PER_DAY}
Başarı Oranı: {(self.tweets_sent_today/config.TWEETS_PER_DAY)*100:.1f}%
Proje: {config.PROJECT_NAME}
Bot Durumu: {'Aktif' if self.is_running else 'Pasif'}
========================
            """
            
            self.logger.info(report)
            
            # Raporu dosyaya kaydet
            with open(f"daily_report_{datetime.now().strftime('%Y%m%d')}.txt", "w", encoding="utf-8") as f:
                f.write(report)
                
        except Exception as e:
            self.logger.error(f"Günlük rapor hatası: {e}")
    
    def manual_tweet(self, custom_content=None):
        """Manuel tweet gönderir"""
        try:
            if custom_content:
                # Özel içerik ile tweet gönder
                success = self.twitter_bot.post_tweet(custom_content)
                if success:
                    self.tweets_sent_today += 1
                    self.last_tweet_time = datetime.now()
                    self.logger.info(f"Manuel tweet gönderildi: {custom_content}")
                return success
            else:
                # Normal tweet oluştur ve gönder
                return self.create_and_post_tweet()
                
        except Exception as e:
            self.logger.error(f"Manuel tweet hatası: {e}")
            return False
    
    def get_bot_status(self):
        """Bot durumunu döndürür"""
        return {
            'is_running': self.is_running,
            'tweets_sent_today': self.tweets_sent_today,
            'daily_limit': config.TWEETS_PER_DAY,
            'last_tweet_time': self.last_tweet_time,
            'next_tweet_in_minutes': self.get_next_tweet_time(),
            'project_name': config.PROJECT_NAME
        }
    
    def get_next_tweet_time(self):
        """Sonraki tweet zamanını hesaplar"""
        if not self.last_tweet_time:
            return 0
        
        time_diff = datetime.now() - self.last_tweet_time
        remaining_seconds = (config.TWEET_INTERVAL_MINUTES * 60) - time_diff.total_seconds()
        return max(0, remaining_seconds / 60)

def main():
    """Ana fonksiyon"""
    print("=== Web3 Twitter Bot ===")
    print(f"Proje: {config.PROJECT_NAME}")
    print(f"Günlük Tweet Hedefi: {config.TWEETS_PER_DAY}")
    print(f"Tweet Aralığı: {config.TWEET_INTERVAL_MINUTES} dakika")
    print("========================")
    
    bot = Web3TwitterBot()
    
    try:
        # Bot durumunu kontrol et
        status = bot.get_bot_status()
        print(f"Bot Durumu: {status}")
        
        # Scheduler'ı başlat
        bot.start_scheduler()
        
    except Exception as e:
        print(f"Bot çalıştırma hatası: {e}")
        bot.logger.error(f"Bot çalıştırma hatası: {e}")

if __name__ == "__main__":
    main()
