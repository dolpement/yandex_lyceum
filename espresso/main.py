import sys
import sqlite3
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem


class CoffeeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('main.ui', self)
        self.conn = sqlite3.connect('coffee.sqlite')
        self.searchButton.clicked.connect(self.search_coffee)
        self.refreshButton.clicked.connect(self.load_all_coffee)        
        self.load_all_coffee()
    
    def load_all_coffee(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM coffee')
        rows = cursor.fetchall()
        self.display_results(rows)
    
    def search_coffee(self):
        search_text = self.searchInput.text().strip()
        if not search_text:
            self.load_all_coffee()
            return
        
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM coffee 
            WHERE name LIKE ? OR taste_description LIKE ?
        ''', (f'%{search_text}%', f'%{search_text}%'))
        rows = cursor.fetchall()
        self.display_results(rows)
    
    def display_results(self, rows):
        self.tableCoffee.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                self.tableCoffee.setItem(i, j, QTableWidgetItem(str(value)))
        
        self.tableCoffee.resizeColumnsToContents()
    
    def closeEvent(self, event):
        self.conn.close()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = CoffeeApp()
    window.show()
    sys.exit(app.exec())