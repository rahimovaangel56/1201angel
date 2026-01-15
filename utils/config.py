API_CONFIG = {
    'exchangerate': {  
        'base_url': 'https://v6.exchangerate-api.com/v6',
        'api_key': 'NEWS_API_KEY',
        'endpoints': {
            'latest': '/latest',
            'pair': '/pair',
            'codes': '/codes'
        }
    }
}

CURRENCIES = [
    'USD', 'EUR', 'GBP', 'JPY', 'CNY', 
    'RUB', 'TRY', 'INR', 'BRL', 'CAD'
]

BASE_CURRENCIES = ['USD', 'EUR', 'RUB']