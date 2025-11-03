import tweepy
import time
import os
import config
from datetime import datetime

class TwitterBot:
    def __init__(self):
        self.api_key = config.TWITTER_API_KEY
        self.api_secret = config.TWITTER_API_SECRET
        self.access_token = config.TWITTER_ACCESS_TOKEN
        self.access_token_secret = config.TWITTER_ACCESS_TOKEN_SECRET
        self.bearer_token = config.TWITTER_BEARER_TOKEN
        
        self.client = None
        self.api = None
        self.setup_twitter_api()
    
    def setup_twitter_api(self):
        """Twitter API'yi kurar"""
        try:
            # OAuth 1.0a User Context (Tweet gönderme için)
            auth = tweepy.OAuth1UserHandler(
                self.api_key,
                self.api_secret,
                self.access_token,
                self.access_token_secret
            )
            
            # API v1.1 (Tweet gönderme için)
            self.api = tweepy.API(auth, wait_on_rate_limit=True)
            
            # API v2 Client (Gelişmiş özellikler için)
            self.client = tweepy.Client(
                bearer_token=self.bearer_token,
                consumer_key=self.api_key,
                consumer_secret=self.api_secret,
                access_token=self.access_token,
                access_token_secret=self.access_token_secret,
                wait_on_rate_limit=True
            )
            
            # API bağlantısını test et
            user = self.api.verify_credentials()
            print(f"Twitter API bağlantısı başarılı: @{user.screen_name}")
            
        except Exception as e:
            print(f"Twitter API kurulum hatası: {e}")
            self.api = None
            self.client = None
    
    def post_tweet(self, content, image_path=None):
        """Tweet gönderir"""
        if not self.api:
            print("Twitter API kurulu değil!")
            return False
        
        try:
            if image_path and os.path.exists(image_path):
                # Görsel ile tweet gönder
                media = self.api.media_upload(image_path)
                tweet = self.api.update_status(
                    status=content,
                    media_ids=[media.media_id]
                )
                print(f"Görsel ile tweet gönderildi: {tweet.id}")
            else:
                # Sadece metin tweet gönder
                tweet = self.api.update_status(status=content)
                print(f"Metin tweet gönderildi: {tweet.id}")
            
            return True
            
        except tweepy.TooManyRequests:
            print("Rate limit aşıldı, bekleniyor...")
            time.sleep(900)  # 15 dakika bekle
            return False
            
        except tweepy.TweepyException as e:
            print(f"Tweet gönderme hatası: {e}")
            return False
    
    def post_tweet_with_media(self, content, image_path):
        """Görsel ile tweet gönderir"""
        return self.post_tweet(content, image_path)
    
    def get_user_timeline(self, count=10):
        """Kullanıcının son tweetlerini alır"""
        if not self.api:
            return []
        
        try:
            tweets = self.api.user_timeline(count=count)
            return [tweet.text for tweet in tweets]
        except Exception as e:
            print(f"Timeline alma hatası: {e}")
            return []
    
    def search_tweets(self, query, count=10):
        """Tweet arama yapar"""
        if not self.api:
            return []
        
        try:
            tweets = tweepy.Cursor(
                self.api.search_tweets,
                q=query,
                lang="en",
                result_type="recent"
            ).items(count)
            
            return [tweet.text for tweet in tweets]
        except Exception as e:
            print(f"Tweet arama hatası: {e}")
            return []
    
    def get_trending_topics(self):
        """Trend konuları alır"""
        if not self.api:
            return []
        
        try:
            # Türkiye trend konuları
            trends = self.api.get_place_trends(23424969)  # Turkey WOEID
            return [trend['name'] for trend in trends[0]['trends'][:10]]
        except Exception as e:
            print(f"Trend konuları alma hatası: {e}")
            return []
    
    def follow_user(self, username):
        """Kullanıcıyı takip eder"""
        if not self.api:
            return False
        
        try:
            self.api.create_friendship(screen_name=username)
            print(f"@{username} takip edildi")
            return True
        except Exception as e:
            print(f"Takip etme hatası: {e}")
            return False
    
    def unfollow_user(self, username):
        """Kullanıcının takibini bırakır"""
        if not self.api:
            return False
        
        try:
            self.api.destroy_friendship(screen_name=username)
            print(f"@{username} takibi bırakıldı")
            return True
        except Exception as e:
            print(f"Takibi bırakma hatası: {e}")
            return False
    
    def like_tweet(self, tweet_id):
        """Tweet'i beğenir"""
        if not self.api:
            return False
        
        try:
            self.api.create_favorite(tweet_id)
            print(f"Tweet beğenildi: {tweet_id}")
            return True
        except Exception as e:
            print(f"Beğenme hatası: {e}")
            return False
    
    def retweet(self, tweet_id):
        """Tweet'i retweet eder"""
        if not self.api:
            return False
        
        try:
            self.api.retweet(tweet_id)
            print(f"Tweet retweet edildi: {tweet_id}")
            return True
        except Exception as e:
            print(f"Retweet hatası: {e}")
            return False
    
    def reply_to_tweet(self, tweet_id, reply_text):
        """Tweet'e yanıt verir"""
        if not self.api:
            return False
        
        try:
            tweet = self.api.update_status(
                status=reply_text,
                in_reply_to_status_id=tweet_id
            )
            print(f"Yanıt gönderildi: {tweet.id}")
            return True
        except Exception as e:
            print(f"Yanıt gönderme hatası: {e}")
            return False
    
    def get_mentions(self, count=10):
        """Mention'ları alır"""
        if not self.api:
            return []
        
        try:
            mentions = self.api.mentions_timeline(count=count)
            return [(mention.id, mention.text, mention.user.screen_name) 
                   for mention in mentions]
        except Exception as e:
            print(f"Mention alma hatası: {e}")
            return []
    
    def get_followers(self, count=20):
        """Takipçileri alır"""
        if not self.api:
            return []
        
        try:
            followers = self.api.get_followers(count=count)
            return [follower.screen_name for follower in followers]
        except Exception as e:
            print(f"Takipçi alma hatası: {e}")
            return []
    
    def get_following(self, count=20):
        """Takip edilenleri alır"""
        if not self.api:
            return []
        
        try:
            following = self.api.get_friends(count=count)
            return [user.screen_name for user in following]
        except Exception as e:
            print(f"Takip edilen alma hatası: {e}")
            return []
    
    def update_profile(self, name=None, description=None, location=None):
        """Profil bilgilerini günceller"""
        if not self.api:
            return False
        
        try:
            self.api.update_profile(
                name=name,
                description=description,
                location=location
            )
            print("Profil güncellendi")
            return True
        except Exception as e:
            print(f"Profil güncelleme hatası: {e}")
            return False
    
    def schedule_tweet(self, content, image_path=None, delay_minutes=0):
        """Tweet'i zamanlanır"""
        if delay_minutes > 0:
            print(f"Tweet {delay_minutes} dakika sonra gönderilecek...")
            time.sleep(delay_minutes * 60)
        
        return self.post_tweet(content, image_path)
    
    def is_rate_limited(self):
        """Rate limit kontrolü"""
        try:
            # Son tweet'i kontrol et
            tweets = self.api.user_timeline(count=1)
            if tweets:
                last_tweet_time = tweets[0].created_at
                time_diff = datetime.now() - last_tweet_time.replace(tzinfo=None)
                
                # Son tweet'ten 1 saatten az geçmişse rate limit var
                if time_diff.total_seconds() < 3600:
                    return True
            return False
        except:
            return False
    
    def get_account_info(self):
        """Hesap bilgilerini alır"""
        if not self.api:
            return None
        
        try:
            user = self.api.verify_credentials()
            return {
                'screen_name': user.screen_name,
                'name': user.name,
                'followers_count': user.followers_count,
                'friends_count': user.friends_count,
                'statuses_count': user.statuses_count,
                'created_at': user.created_at,
                'description': user.description,
                'location': user.location,
                'verified': user.verified
            }
        except Exception as e:
            print(f"Hesap bilgisi alma hatası: {e}")
            return None
