import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from parsing.web_parser import HabrParser

def main():
    print("=" * 50)
    print("ЗАПУСК ПАРСИНГА HABR.COM")
    print("=" * 50)
    
    with HabrParser(headless=True) as parser:
        articles = parser.parse_articles(page_count=2)
        
        if articles:
            import pandas as pd
            df = pd.DataFrame(articles)
            os.makedirs('parsing/data', exist_ok=True)
            df.to_csv('parsing/data/habr_articles.csv', index=False, encoding='utf-8-sig')
            
            print(f"✅ Данные сохранены: parsing/data/habr_articles.csv")
            print(f"   Записей: {len(df)}")
            print("\nПервые 3 записи:")
            print(df.head(3).to_string(index=False))
        else:
            print("❌ Не удалось собрать данные")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()