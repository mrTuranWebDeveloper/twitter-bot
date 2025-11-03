import requests
import json
import time
import random
from bs4 import BeautifulSoup
from textblob import TextBlob
import config

class Web3ProjectResearcher:
    def __init__(self):
        self.project_name = config.PROJECT_NAME
        self.project_website = config.PROJECT_WEBSITE
        self.research_sources = config.RESEARCH_SOURCES
        
    def get_project_data(self):
        """Proje hakkında temel verileri toplar"""
        data = {
            'name': self.project_name,
            'website': self.project_website,
            'price_data': self.get_price_data(),
            'market_data': self.get_market_data(),
            'technical_data': self.get_technical_data(),
            'news_data': self.get_news_data(),
            'social_data': self.get_social_data()
        }
        return data
    
    def get_price_data(self):
        """CoinGecko API'den fiyat verilerini alır"""
        try:
            # Zama için CoinGecko API
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {
                'ids': 'zama',  # CoinGecko'daki ID
                'vs_currencies': 'usd',
                'include_24hr_change': 'true',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true'
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Fiyat verisi alınırken hata: {e}")
            return None
    
    def get_market_data(self):
        """Piyasa verilerini toplar"""
        try:
            # CoinMarketCap API (ücretsiz tier)
            url = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest"
            headers = {
                'X-CMC_PRO_API_KEY': 'your_cmc_api_key',  # Ücretsiz API key gerekli
                'Accept': 'application/json'
            }
            params = {
                'symbol': 'ZAMA',
                'convert': 'USD'
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Piyasa verisi alınırken hata: {e}")
            return None
    
    def get_technical_data(self):
        """Teknik analiz verilerini toplar"""
        try:
            # GitHub API'den proje aktivitesi
            github_url = f"https://api.github.com/repos/{self.project_name.lower().replace(' ', '-')}"
            response = requests.get(github_url, timeout=10)
            
            if response.status_code == 200:
                repo_data = response.json()
                return {
                    'stars': repo_data.get('stargazers_count', 0),
                    'forks': repo_data.get('forks_count', 0),
                    'last_updated': repo_data.get('updated_at', ''),
                    'language': repo_data.get('language', 'Unknown')
                }
        except Exception as e:
            print(f"Teknik veri alınırken hata: {e}")
            return None
    
    def get_news_data(self):
        """Haber verilerini toplar"""
        news_topics = [
            f"{self.project_name} cryptocurrency news",
            f"{self.project_name} blockchain updates",
            f"{self.project_name} FHE technology",
            f"{self.project_name} confidential blockchain"
        ]
        
        # Basit web scraping ile haber toplama
        news_items = []
        for topic in news_topics[:2]:  # İlk 2 konuyu araştır
            try:
                # Google News benzeri arama
                search_url = f"https://www.google.com/search?q={topic.replace(' ', '+')}&tbm=nws"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = requests.get(search_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    # Basit haber başlığı çıkarma
                    headlines = soup.find_all('h3', class_='zBAuLc')
                    for headline in headlines[:3]:
                        news_items.append(headline.get_text())
                        
                time.sleep(1)  # Rate limiting
            except Exception as e:
                print(f"Haber araştırması hatası: {e}")
                
        return news_items
    
    def get_social_data(self):
        """Sosyal medya verilerini toplar"""
        try:
            # Twitter API ile hashtag analizi
            social_data = {
                'hashtags': [f"#{self.project_name.replace(' ', '')}", "#Web3", "#FHE", "#ConfidentialBlockchain"],
                'mentions': [config.PROJECT_TWITTER],
                'engagement_keywords': ['FHE', 'confidential', 'blockchain', 'privacy', 'encryption']
            }
            return social_data
        except Exception as e:
            print(f"Sosyal veri alınırken hata: {e}")
            return None
    
    def generate_tweet_content(self, data):
        """Toplanan verilerden tweet içeriği oluşturur"""
        tweet_templates = [
            f"{self.project_name} Protocol continues to advance confidential blockchain technology with FHE implementation. {config.PROJECT_TWITTER}",
            f"Technical analysis shows {self.project_name} maintaining strong fundamentals in the confidential DeFi space. {config.PROJECT_TWITTER}",
            f"{self.project_name} FHE technology enables private smart contracts on any L1 or L2 blockchain. {config.PROJECT_TWITTER}",
            f"Market data indicates {self.project_name} positioning as a key infrastructure provider for Web3 confidentiality. {config.PROJECT_TWITTER}",
            f"{self.project_name} development activity demonstrates ongoing commitment to confidential blockchain innovation. {config.PROJECT_TWITTER}",
            f"{self.project_name} Protocol brings compliant confidentiality to onchain finance using Fully Homomorphic Encryption. {config.PROJECT_TWITTER}",
            f"Confidential DeFi applications are now possible with {self.project_name} FHE technology on any blockchain. {config.PROJECT_TWITTER}",
            f"{self.project_name} enables confidential token swaps, lending, and yield farming while maintaining public verifiability. {config.PROJECT_TWITTER}",
            f"Privacy in blockchain is essential for institutional adoption. {self.project_name} Protocol makes it possible. {config.PROJECT_TWITTER}",
            f"{self.project_name} FHE technology keeps onchain data encrypted at all times, even during processing. {config.PROJECT_TWITTER}"
        ]
        
        # Veriye göre özelleştirilmiş tweet'ler
        if data.get('price_data'):
            price_info = data['price_data'].get('zama', {})
            if price_info:
                current_price = price_info.get('usd', 0)
                change_24h = price_info.get('usd_24h_change', 0)
                
                if change_24h > 0:
                    tweet = f"{self.project_name} trading at ${current_price:.4f} with +{change_24h:.2f}% gain in 24h. FHE technology adoption continues to drive value. {config.PROJECT_TWITTER}"
                else:
                    tweet = f"{self.project_name} current price ${current_price:.4f} reflects market conditions. Long-term fundamentals remain strong for confidential blockchain infrastructure. {config.PROJECT_TWITTER}"
                
                return tweet
        
        # Teknik veri varsa
        if data.get('technical_data'):
            tech_data = data['technical_data']
            stars = tech_data.get('stars', 0)
            language = tech_data.get('language', 'Unknown')
            
            tweet = f"{self.project_name} GitHub repository shows {stars} stars with active development in {language}. Community engagement demonstrates project credibility. {config.PROJECT_TWITTER}"
            return tweet
        
        # Varsayılan template
        return random.choice(tweet_templates)
    
    def research_and_generate_tweet(self):
        """Ana araştırma ve tweet oluşturma fonksiyonu"""
        print(f"{self.project_name} için araştırma başlatılıyor...")
        
        # Veri toplama
        project_data = self.get_project_data()
        
        # Tweet içeriği oluşturma
        tweet_content = self.generate_tweet_content(project_data)
        
        # Tweet uzunluğunu kontrol et
        if len(tweet_content) > config.MAX_TWEET_LENGTH:
            tweet_content = tweet_content[:config.MAX_TWEET_LENGTH-3] + "..."
        
        return {
            'content': tweet_content,
            'data': project_data,
            'timestamp': time.time()
        }