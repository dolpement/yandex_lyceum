import sqlite3

conn = sqlite3.connect('coffee.sqlite')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS coffee (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roast_level TEXT NOT NULL,
    grind_type TEXT NOT NULL,
    taste_description TEXT,
    price REAL NOT NULL,
    package_volume TEXT NOT NULL
)
''')

cursor.execute('SELECT COUNT(*) FROM coffee')
count = cursor.fetchone()[0]

if count == 0:
    coffees = [
        ('Эфиопия Иргачефф', 'Светлая', 'в зернах', 'Цитрусовые ноты, жасмин', 850.00, '250 г'),
        ('Колумбия Супремо', 'Средняя', 'молотый', 'Орехи, карамель, шоколад', 720.00, '250 г'),
        ('Бразилия Сантос', 'Тёмная', 'в зернах', 'Горький шоколад, орехи', 650.00, '500 г'),
        ('Гватемала Антигуа', 'Средняя', 'молотый', 'Копчёные ноты, тёмный шоколад', 890.00, '250 г'),
        ('Суматра Манделинг', 'Тёмная', 'в зернах', 'Пряности, кедр, травы', 780.00, '250 г'),
    ]

    cursor.executemany('''
    INSERT INTO coffee (name, roast_level, grind_type, taste_description, price, package_volume)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', coffees)
    print(f"Добавлено {len(coffees)} записей")

conn.commit()
conn.close()