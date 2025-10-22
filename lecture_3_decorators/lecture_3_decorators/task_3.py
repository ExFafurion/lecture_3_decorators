import requests
from bs4 import BeautifulSoup
from datetime import datetime
import os

# Получаем путь к директории скрипта
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Декоратор logger из задания 2
def logger(path):
    # Преобразуем относительный путь в абсолютный
    if not os.path.isabs(path):
        path = os.path.join(SCRIPT_DIR, path)
    
    def __logger(old_function):
        def new_function(*args, **kwargs):
            result = old_function(*args, **kwargs)
            
            log_entry = f"{datetime.now()} - Вызов функции: {old_function.__name__}\n"
            log_entry += f"Аргументы: args={args}, kwargs={kwargs}\n"
            
            # Для длинных результатов показываем только тип и длину
            if isinstance(result, (list, dict, str)) and len(str(result)) > 200:
                result_preview = f"Результат: {type(result).__name__} длиной {len(str(result))} символов"
            else:
                result_preview = f"Результат: {result}"
            
            log_entry += f"{result_preview}\n{'-'*50}\n"
            
            with open(path, 'a', encoding='utf-8') as log_file:
                log_file.write(log_entry)
            
            return result
        
        return new_function
    return __logger

# Применяем декоратор к ключевым функциям
@logger('habr_parser.log')
def get_page_content(url):
    """Получает содержимое страницы"""
    response = requests.get(url)
    response.raise_for_status()
    return response.text

@logger('habr_parser.log')
def parse_articles(html_content, keywords):
    """Парсит статьи и фильтрует по ключевым словам"""
    soup = BeautifulSoup(html_content, 'html.parser')
    articles = soup.find_all('article')
    
    matching_articles = []
    
    for article in articles:
        preview_text = ""
        
        # Заголовок
        title_element = article.find('h2')
        if title_element:
            title_text = title_element.get_text().strip()
            preview_text += title_text.lower() + " "
        
        # Текст превью
        preview_element = article.find(class_=lambda x: x and any(cls in str(x) for cls in 
                                ['article-formatted-body', 'tm-article-body', 'tm-article-snippet']))
        if preview_element:
            preview_text += preview_element.get_text().lower() + " "
        
        # Хабы (теги)
        hubs = article.find_all(class_=lambda x: x and any(cls in str(x) for cls in 
                          ['tm-article-snippet__hubs-item', 'hub-link']))
        for hub in hubs:
            preview_text += hub.get_text().lower() + " "

        # Проверяем наличие ключевых слов
        if any(keyword.lower() in preview_text for keyword in keywords):
            # Извлекаем данные для вывода
            title = title_text if title_element else "Без заголовка"
            
            # Ссылка
            link_element = article.find('a', class_='tm-title__link')
            if link_element:
                relative_link = link_element.get('href', '')
                full_link = f"https://habr.com{relative_link}" if relative_link.startswith('/') else relative_link
            else:
                full_link = "Ссылка не найдена"
            
            # Дата
            date_element = article.find('time')
            if date_element:
                date = date_element.get('title', '').split(',')[0]
            else:
                date = "Дата не указана"
            
            matching_articles.append({
                'date': date,
                'title': title,
                'link': full_link
            })
    
    return matching_articles

@logger('habr_parser.log')
def print_articles(articles):
    """Выводит найденные статьи"""
    print("Найденные статьи по ключевым словам:")
    print("=" * 80)
    
    if not articles:
        print("Статьи по заданным ключевым словам не найдены.")
        return 0
    
    for article in articles:
        print(f"{article['date']} – {article['title']} – {article['link']}")
    
    return len(articles)

# Основная функция
def main():
    # Определяем список ключевых слов:
    KEYWORDS = ['дизайн', 'фото', 'web', 'python']
    
    # URL страницы со свежими статьями
    url = 'https://habr.com/ru/articles/'
    
    try:
        # Используем абсолютный путь для лог-файла
        log_path = os.path.join(SCRIPT_DIR, 'habr_parser.log')
        
        # Удаляем старый лог-файл если существует
        if os.path.exists(log_path):
            os.remove(log_path)
        
        print("Начинаем парсинг Habr...")
        print(f"Лог будет сохранен в: {log_path}")
        
        # Получаем содержимое страницы
        html_content = get_page_content(url)
        
        # Парсим статьи
        articles = parse_articles(html_content, KEYWORDS)
        
        # Выводим результаты
        articles_count = print_articles(articles)
        
        print(f"\nВсего найдено статей: {articles_count}")
        print(f"Лог выполнения записан в файл: {log_path}")
        
    except requests.RequestException as e:
        print(f"Ошибка при подключении к сайту: {e}")
    except Exception as e:
        print(f"Произошла ошибка: {e}")

if __name__ == '__main__':
    main()