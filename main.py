import psycopg2
import json
import new

# cоздание таблиц
def create_tables():
    conn = psycopg2.connect(dbname="dbmy", user="postgres", password="1234", host="postgres", port="5432")
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id SERIAL PRIMARY KEY,
            title TEXT,
            genre TEXT,
            about TEXT,
            year integer,
            link TEXT
        )
    ''')

    conn.commit()
    cursor.close()
    conn.close()


# импорт книг
def import_books(file_path):
    conn = psycopg2.connect(dbname="dbmy", user="postgres", password="1234", host="postgres", port="5432")
    cursor = conn.cursor()

    with open(file_path, 'r',encoding='utf-8') as file:
        data = json.load(file)
        for i in data['emp_details']:
            [title,genre,about,year,link] = [i["name"],i["genre"],i["about"],i["year"],i["link"]]
            cursor.execute('INSERT INTO books (title,genre,about,year,link) VALUES (%s, %s, %s, %s, %s)',
                           (title,genre,about,year,link))

    conn.commit()
    cursor.close()
    conn.close()


# статистика
def show_statistics():
    conn = psycopg2.connect(dbname="dbmy", user="postgres", password="1234", host="postgres", port="5432")
    cursor = conn.cursor()

    cursor.execute('SELECT year, COUNT(*) FROM books GROUP BY year')
    year_stats = cursor.fetchall()

    cursor.execute('SELECT genre FROM books')
    words = {}

    for (sentence,) in cursor.fetchall():
         for word in sentence.split(','):
             word = word.lower().strip(',.!?"«;»{}()')
             words[word] = words.get(word, 0) + 1

    popular_words = sorted(words.items(), key=lambda x: x[1], reverse=True)[:10]

    cursor.close()
    conn.close()

    return year_stats, popular_words


# поиск по описанию книг
def search_books(query):
    conn = psycopg2.connect(dbname="dbmy", user="postgres", password="1234", host="postgres", port="5432")
    cursor = conn.cursor()

    # поиск по описанию
    cursor.execute('SELECT title FROM books WHERE genre ILIKE %s OR about ILIKE %s',
                   ('%' + query + '%', '%' + query + '%'))
    books_found = cursor.fetchall()

    cursor.close()
    conn.close()

    return books_found


# поиск в тексте книг
def count_word_in_file(target_word):
    conn = psycopg2.connect(dbname="dbmy", user="postgres", password="1234", host="postgres", port="5432")
    cursor = conn.cursor()
    rez = ''

    cursor.execute('SELECT title, link FROM books')
    for (title,link_book) in cursor.fetchall():
        count = 0
        with open(link_book, 'r', encoding='utf-8') as file:
            for line in file:
                words = line.lower().split()
                count += words.count(target_word.lower())
        if count>0: rez = title

    cursor.close()
    conn.close()

    return rez


if __name__ == '__main__':
    new.new()
    create_tables()  # cоздание таблиц
    import_books('book_desc.json')  # импорт книг

    year_stats, popular_words = show_statistics()  # статистика
    print('Количество книг по годам (год, количество):')
    print(*year_stats, sep="\n")
    print("\nЖанры по популярности (жанр, количество раз):")
    print(*popular_words, sep="\n")

    # request = input("Введите параметр поиска книги: ")
    request = 'Яга'
    found_books = search_books(request)  # поиск по описанию книг
    if not found_books:
        found_file = count_word_in_file(request)  # поиск в файлах
        if not found_file:
            print("Книг для такого запроса нет")
        else:
            print("Текст встерчается в книге: ", found_file)
    else:
        print("Текст встерчается в описании книги: ",*found_books, sep="\n")
