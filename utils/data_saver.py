import pandas as pd
import json
import os
from typing import List, Dict
from datetime import datetime

class DataSaver:
    """Класс для сохранения данных в различные форматы"""
    
    @staticmethod
    def save_to_csv(data: List[Dict], filename: str, encoding: str = 'utf-8-sig'):
        """
        Сохранение данных в CSV
        
        Args:
            data: Список словарей с данными
            filename: Путь к файлу
            encoding: Кодировка файла
        
        Returns:
            True если успешно, False если ошибка
        """
        if not data:
            print("⚠ Нет данных для сохранения")
            return False
        
        try:
            # Создаем директорию если нет
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # Конвертируем в DataFrame
            df = pd.DataFrame(data)
            
            # Сохраняем в CSV
            df.to_csv(filename, index=False, encoding=encoding)
            
            print(f"✓ Данные сохранены в CSV: {filename}")
            print(f"  Записей: {len(df)} | Колонок: {len(df.columns)}")
            
            # Показываем информацию о файле
            try:
                file_size = os.path.getsize(filename) / 1024  # KB
                print(f"  Размер файла: {file_size:.2f} KB")
            except:
                pass
            
            # Показываем первые 3 строки
            print("\n  Первые 3 записи:")
            print("  " + "-" * 40)
            print(df.head(3).to_string(index=False))
            
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при сохранении CSV: {e}")
            return False
    
    @staticmethod
    def save_to_json(data: List[Dict], filename: str, indent: int = 2):
        """
        Сохранение данных в JSON
        
        Args:
            data: Список словарей с данными
            filename: Путь к файлу
            indent: Отступы в JSON файле
        """
        try:
            # Создаем директорию если нет
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # Сохраняем в JSON
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=indent)
            
            print(f"✓ Данные сохранены в JSON: {filename}")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при сохранении JSON: {e}")
            return False
    
    @staticmethod
    def save_to_excel(data: List[Dict], filename: str, sheet_name: str = 'Data'):
        """
        Сохранение данных в Excel
        
        Args:
            data: Список словарей с данными
            filename: Путь к файлу
            sheet_name: Название листа
        """
        try:
            # Создаем директорию если нет
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # Конвертируем в DataFrame
            df = pd.DataFrame(data)
            
            # Сохраняем в Excel
            df.to_excel(filename, index=False, sheet_name=sheet_name)
            
            print(f"✓ Данные сохранены в Excel: {filename}")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при сохранении Excel: {e}")
            return False
    
    @staticmethod
    def print_data_summary(data: List[Dict], name: str = "данных"):
        """
        Печать сводки по данным
        
        Args:
            data: Список словарей с данными
            name: Название набора данных
        """
        if not data:
            print(f"⚠ Нет {name} для анализа")
            return
        
        df = pd.DataFrame(data)
        
        print(f"\n{'='*60}")
        print(f"СВОДКА ПО {name.upper()}:")
        print(f"{'='*60}")
        print(f"Всего записей: {len(df)}")
        print(f"Колонок: {len(df.columns)}")
        
        print("\nКолонки и их типы:")
        print("-" * 40)
        for col in df.columns:
            dtype = str(df[col].dtype)
            non_null = df[col].count()
            print(f"  {col:<20} | {dtype:<10} | Не пустых: {non_null}/{len(df)}")
        
        print(f"\nПервые 3 записи:")
        print("-" * 40)
        print(df.head(3).to_string(index=False))
        
        print(f"\nПример данных в каждой колонке:")
        print("-" * 40)
        for col in df.columns:
            sample = df[col].iloc[0] if len(df) > 0 else "N/A"
            if isinstance(sample, str) and len(sample) > 50:
                sample = sample[:50] + "..."
            print(f"  {col}: {sample}")
        
        print(f"\n{'='*60}")
    
    @staticmethod
    def get_data_info(data: List[Dict]) -> Dict:
        """
        Получение информации о данных
        
        Args:
            data: Список словарей с данными
        
        Returns:
            Словарь с информацией о данных
        """
        if not data:
            return {}
        
        df = pd.DataFrame(data)
        
        info = {
            'total_records': len(df),
            'total_columns': len(df.columns),
            'columns': list(df.columns),
            'dtypes': {col: str(df[col].dtype) for col in df.columns},
            'missing_values': {col: df[col].isnull().sum() for col in df.columns},
            'first_record': df.iloc[0].to_dict() if len(df) > 0 else {}
        }
        
        return info
    
    @staticmethod
    def save_with_timestamp(data: List[Dict], base_filename: str, format: str = 'csv'):
        """
        Сохранение данных с временной меткой в имени файла
        
        Args:
            data: Список словарей с данными
            base_filename: Базовое имя файла (без расширения)
            format: Формат файла ('csv', 'json', 'excel')
        """
        # Добавляем временную метку
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{base_filename}_{timestamp}"
        
        if format == 'csv':
            filename += '.csv'
            return DataSaver.save_to_csv(data, filename)
        elif format == 'json':
            filename += '.json'
            return DataSaver.save_to_json(data, filename)
        elif format == 'excel':
            filename += '.xlsx'
            return DataSaver.save_to_excel(data, filename)
        else:
            print(f"✗ Неподдерживаемый формат: {format}")
            return False