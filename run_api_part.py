import sys
import os

# Добавляем путь к проекту
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

print("=" * 60)
print("ВЫБОР РЕЖИМА СБОРА ДАННЫХ ЧЕРЕЗ API")
print("=" * 60)

def run_exchange_api():
    """Запуск сбора курсов валют"""
    print("\nЗапуск сбора курсов валют...")
    os.system('python run_exchange_api.py')

def run_weather_api():
    """Запуск сбора данных о погоде"""
    print("\nЗапуск сбора данных о погоде...")
    os.system('python run_weather_api.py')  # Создай аналогичный файл

def run_news_api():
    """Запуск сбора новостей"""
    print("\nЗапуск сбора новостей...")
    from collecting_from_api.api_collector import NewsDataCollector
    from utils.config import TOPICS
    
    collector = NewsDataCollector()
    news_data = collector.collect_by_topics(TOPICS[:2])
    
    if news_data:
        collector.save_to_csv(news_data, 'collecting_from_api/data/news_data.csv')

def main():
    print("\nДоступные API:")
    print("1. ExchangeRate-API (курсы валют) - РЕКОМЕНДУЕТСЯ")
    print("2. OpenWeatherMap (погода)")
    print("3. NewsAPI (новости)")
    
    choice = input("\nВведите номер API (1-3): ").strip()
    
    if choice == '1':
        run_exchange_api()
    elif choice == '2':
        run_weather_api()
    elif choice == '3':
        run_news_api()
    else:
        print("❌ Неверный выбор. Запускаю ExchangeRate-API по умолчанию...")
        run_exchange_api()

if __name__ == "__main__":
    main()