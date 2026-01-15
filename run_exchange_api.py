import sys
import os
import json
import time

# Добавляем путь к проекту
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

print("=" * 60)
print("СБОР КУРСОВ ВАЛЮТ ЧЕРЕЗ EXCHANGERATE-API")
print("=" * 60)

try:
    from collecting_from_api.api_collector import ExchangeRateDataCollector
    from utils.config import CURRENCIES, BASE_CURRENCIES
    
    # Создаем сборщик курсов валют
    print("Создаем сборщик курсов валют...")
    exchange_collector = ExchangeRateDataCollector()
    
    # 1. Получаем все поддерживаемые валюты
    print("\n1. Получаем список всех валют...")
    all_currencies = exchange_collector.get_all_currencies()
    
    if all_currencies:
        print(f"✅ Поддерживается {len(all_currencies)} валют")
        
        # Сохраняем список валют
        currencies_file = 'collecting_from_api/data/all_currencies.csv'
        exchange_collector.save_to_csv(all_currencies, currencies_file)
        
        # Сохраняем в JSON для удобства
        json_file = 'collecting_from_api/data/all_currencies.json'
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(all_currencies, f, ensure_ascii=False, indent=2)
        print(f"   Список валют сохранен в JSON: {json_file}")
    
    # 2. Собираем курсы для основных валют
    print("\n2. Собираем курсы валют...")
    exchange_rates = exchange_collector.collect_multiple_rates(
        base_currencies=BASE_CURRENCIES,
        target_currencies=CURRENCIES
    )
    
    if exchange_rates:
        # Сохраняем в CSV
        rates_file = 'collecting_from_api/data/exchange_rates.csv'
        exchange_collector.save_to_csv(exchange_rates, rates_file)
        
        # 3. Делаем анализ для USD
        print("\n3. Анализируем курсы валют...")
        usd_analysis = exchange_collector.get_currency_analysis('USD')
        
        if usd_analysis:
            print(f"\n📊 АНАЛИЗ КУРСОВ ВАЛЮТ (база: USD):")
            print("-" * 40)
            print(f"Всего валют: {usd_analysis['total_currencies']}")
            print(f"Самая сильная валюта: {usd_analysis['strongest_currency']} "
                  f"({usd_analysis['strongest_rate']:.4f})")
            print(f"Самая слабая валюта: {usd_analysis['weakest_currency']} "
                  f"({usd_analysis['weakest_rate']:.4f})")
            print(f"Средний курс: {usd_analysis['average_rate']:.4f}")
            
            print("\nСредние курсы по регионам:")
            for region, rate in usd_analysis['regional_averages'].items():
                region_name = region.replace('_', ' ').title()
                print(f"  {region_name}: {rate:.4f}")
            
            # Сохраняем анализ
            analysis_file = 'collecting_from_api/data/currency_analysis.json'
            with open(analysis_file, 'w', encoding='utf-8') as f:
                json.dump(usd_analysis, f, ensure_ascii=False, indent=2)
            print(f"\n✅ Анализ сохранен в: {analysis_file}")
        
        # 4. Получаем конкретные пары валют
        print("\n4. Получаем конкретные валютные пары...")
        currency_pairs = [
            ('USD', 'EUR'),
            ('USD', 'RUB'),
            ('EUR', 'RUB'),
            ('USD', 'JPY'),
            ('EUR', 'GBP')
        ]
        
        pair_data = []
        for from_curr, to_curr in currency_pairs:
            print(f"  Пара: {from_curr}/{to_curr}")
            pair = exchange_collector.get_currency_pair(from_curr, to_curr, 100)
            if pair:
                pair_data.append(pair)
            time.sleep(1)
        
        if pair_data:
            pairs_file = 'collecting_from_api/data/currency_pairs.csv'
            exchange_collector.save_to_csv(pair_data, pairs_file)
            print(f"\n✅ Данные по парам сохранены в: {pairs_file}")
        
        print(f"\n🎉 ВСЁ ВЫПОЛНЕНО!")
        print(f"   Основные курсы: {rates_file}")
        print(f"   Список валют: {currencies_file}")
        print(f"   Валютные пары: {pairs_file}")
        
    else:
        print("\n❌ Не удалось собрать курсы валют.")
        print("   Проверь API ключ ExchangeRate-API в файле .env")
        
except ImportError as e:
    print(f"\n❌ Ошибка импорта: {e}")
    print("Проверь, что все файлы созданы:")
    print("1. collecting_from_api/api_collector.py")
    print("2. utils/config.py")
except Exception as e:
    print(f"\n❌ Неожиданная ошибка: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)