import requests
import pandas as pd
import time
from typing import Dict, List, Optional
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class APIDataCollector:
    """Базовый класс для сбора данных через API"""
    
    def __init__(self, api_name: str):
        self.api_name = api_name
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Настройка HTTP сессии"""
        self.session.headers.update({
            'User-Agent': 'StudentDataCollector/1.0',
            'Accept': 'application/json'
        })
    
    def make_request(self, endpoint: str, params: Dict = None) -> Dict:
        """Выполнение API запроса"""
        try:
            # Для ExchangeRate-API ключ должен быть в URL, а не в параметрах
            if self.api_name == 'exchangerate':
                api_key = os.getenv('EXCHANGERATE_API_KEY')
                if not api_key:
                    print("❌ ОШИБКА: EXCHANGERATE_API_KEY не найден в .env!")
                    print("   Добавь в .env: EXCHANGERATE_API_KEY=твой_ключ")
                    return {}
                
                # Правильный URL для ExchangeRate-API
                url = f"https://v6.exchangerate-api.com/v6/{api_key}{endpoint}"
            else:
                # Для других API используем config
                from utils.config import API_CONFIG
                url = f"{API_CONFIG[self.api_name]['base_url']}{endpoint}"
            
            params = params or {}
            
            print(f"  Запрос к: {url[:80]}...")  # Показываем только часть URL
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            print(f"  ✅ Ответ получен (статус: {response.status_code})")
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"  ❌ Ошибка запроса: {e}")
            if hasattr(e.response, 'text'):
                print(f"  Ответ сервера: {e.response.text[:200]}")
            return {}
    
    def save_to_csv(self, data: List[Dict], filename: str):
        """Сохранение данных в CSV"""
        if not data:
            print("❌ Нет данных для сохранения")
            return
            
        df = pd.DataFrame(data)
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        
        print(f"✅ Данные сохранены в {filename}")
        print(f"   Всего записей: {len(df)}")
        print("\n   Первые 2 записи:")
        print(df.head(2).to_string(index=False))


class ExchangeRateDataCollector(APIDataCollector):
    """Сборщик курсов валют через ExchangeRate-API"""
    
    def __init__(self):
        super().__init__('exchangerate')
        self.api_key = os.getenv('EXCHANGERATE_API_KEY')
        
        if not self.api_key or self.api_key == '5db4163b3a91c6d3b5a7a4b7':
            print("⚠ ВНИМАНИЕ: Используется тестовый ключ или ключ отсутствует!")
            print("  1. Получи бесплатный ключ на https://www.exchangerate-api.com")
            print("  2. Добавь в .env: EXCHANGERATE_API_KEY=твой_настоящий_ключ")
    
    def get_all_currencies(self) -> List[Dict]:
        """
        Получение списка всех поддерживаемых валют
        
        Returns:
            Список словарей с валютами
        """
        data = self.make_request('/codes')
        
        if data.get('result') == 'success':
            currencies = []
            for currency in data['supported_codes']:
                currencies.append({
                    'code': currency[0],
                    'name': currency[1],
                    'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
            return currencies
        else:
            print(f"❌ Ошибка при получении списка валют: {data.get('error-type')}")
            return []

    def get_latest_rates(self, base_currency: str = 'USD') -> Optional[Dict]:
        """
        Получение последних курсов валют
        """
        # Для ExchangeRate-API базовая валюта указывается в параметрах
        data = self.make_request('/latest', {'base': base_currency})
        
        if data.get('result') == 'success':
            return self._parse_exchange_data(data, base_currency)
        else:
            error_type = data.get('error-type', 'Неизвестная ошибка')
            print(f"❌ Ошибка API: {error_type}")
            
            # Покажем больше информации об ошибке
            if 'error-type' in data:
                print(f"  Детали: {data}")
            
            return None
    
    # Остальные методы оставляем как есть