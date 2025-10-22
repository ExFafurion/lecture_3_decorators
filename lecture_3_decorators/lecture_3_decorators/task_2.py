import os
from datetime import datetime

# Получаем путь к директории скрипта
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def logger(path):
    # Преобразуем относительный путь в абсолютный
    if not os.path.isabs(path):
        path = os.path.join(SCRIPT_DIR, path)
    
    def __logger(old_function):
        def new_function(*args, **kwargs):
            # Вызываем оригинальную функцию и сохраняем результат
            result = old_function(*args, **kwargs)
            
            # Формируем строку для записи в лог
            log_entry = f"""
{datetime.now()} - Вызов функции: {old_function.__name__}
Аргументы: args={args}, kwargs={kwargs}
Результат: {result}
"""
            
            # Записываем в указанный файл
            with open(path, 'a', encoding='utf-8') as log_file:
                log_file.write(log_entry + '\n')
            
            return result
        
        return new_function
    return __logger

def test_2():
    paths = ('log_1.log', 'log_2.log', 'log_3.log')

    for path in paths:
        # Преобразуем путь к абсолютному
        full_path = os.path.join(SCRIPT_DIR, path)
        if os.path.exists(full_path):
            os.remove(full_path)

        @logger(path)  # Декоратор сам преобразует путь
        def hello_world():
            return 'Hello World'

        @logger(path)
        def summator(a, b=0):
            return a + b

        @logger(path)
        def div(a, b):
            return a / b

        assert 'Hello World' == hello_world(), "Функция возвращает 'Hello World'"
        result = summator(2, 2)
        assert isinstance(result, int), 'Должно вернуться целое число'
        assert result == 4, '2 + 2 = 4'
        result = div(6, 2)
        assert result == 3, '6 / 2 = 3'
        summator(4.3, b=2.2)

    print(f"Файлы созданы в директории: {SCRIPT_DIR}")
    
    for path in paths:
        full_path = os.path.join(SCRIPT_DIR, path)
        assert os.path.exists(full_path), f'файл {full_path} должен существовать'
        
        print(f"✓ Файл: {full_path}")

        with open(full_path, encoding='utf-8') as log_file:
            log_file_content = log_file.read()

        assert 'summator' in log_file_content, 'должно записаться имя функции'

        for item in (4.3, 2.2, 6.5):
            assert str(item) in log_file_content, f'{item} должен быть записан в файл'

if __name__ == '__main__':
    test_2()
    print("Задание 2 выполнено успешно! Файлы созданы рядом со скриптом.")