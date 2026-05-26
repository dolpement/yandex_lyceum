import sys
import os
import sqlite3
from PyQt6 import uic
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTableWidgetItem, 
                            QMessageBox, QDialog, QPushButton)


class AddEditCoffeeDialog(QDialog):
    def __init__(self, parent=None, coffee_id=None):
        super().__init__(parent)
        uic.loadUi('addEditCoffeeForm.ui', self)
        
        self.coffee_id = coffee_id
        self.conn = parent.conn if parent else None
        
        if coffee_id:
            self.setWindowTitle("Редактирование записи о кофе")
            self.load_coffee_data()
        else:
            self.setWindowTitle("Добавление новой записи о кофе")
        
        self.buttonSave.clicked.connect(self.save_coffee)
        self.buttonCancel.clicked.connect(self.reject)
    
    def load_coffee_data(self):
        if not self.conn or not self.coffee_id:
            return
        
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM coffee WHERE id = ?', (self.coffee_id,))
        row = cursor.fetchone()
        
        if row:
            self.lineName.setText(row[1])
            
            index = self.comboRoast.findText(row[2])
            if index >= 0:
                self.comboRoast.setCurrentIndex(index)
            
            index = self.comboGrind.findText(row[3])
            if index >= 0:
                self.comboGrind.setCurrentIndex(index)
            
            self.textTaste.setPlainText(row[4] if row[4] else "")
            self.spinPrice.setValue(row[5])
            self.lineVolume.setText(row[6])
    
    def save_coffee(self):
        name = self.lineName.text().strip()
        roast = self.comboRoast.currentText()
        grind = self.comboGrind.currentText()
        taste = self.textTaste.toPlainText().strip()
        price = self.spinPrice.value()
        volume = self.lineVolume.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "Название сорта не может быть пустым!")
            return
        if not volume:
            QMessageBox.warning(self, "Ошибка", "Объём упаковки не может быть пустым!")
            return
        
        if not self.conn:
            QMessageBox.critical(self, "Ошибка", "Нет подключения к базе данных!")
            return
        
        cursor = self.conn.cursor()
        
        if self.coffee_id:
            # Обновление существующей записи
            cursor.execute('''
                UPDATE coffee 
                SET name = ?, roast_level = ?, grind_type = ?, 
                    taste_description = ?, price = ?, package_volume = ?
                WHERE id = ?
            ''', (name, roast, grind, taste, price, volume, self.coffee_id))
        else:
            # Добавление новой записи
            cursor.execute('''
                INSERT INTO coffee (name, roast_level, grind_type, taste_description, price, package_volume)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, roast, grind, taste, price, volume))
        
        self.conn.commit()
        self.accept()


class CoffeeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        if not os.path.exists('coffee.sqlite'):
            QMessageBox.critical(
                self, 
                "Ошибка", 
                "Файл базы данных coffee.sqlite не найден!\n"
                "Запустите сначала create_db.py"
            )
            sys.exit(1)
        
        try:
            uic.loadUi('main.ui', self)
        except FileNotFoundError:
            QMessageBox.critical(
                self, 
                "Ошибка", 
                "Файл интерфейса main.ui не найден!"
            )
            sys.exit(1)
        
        try:
            self.conn = sqlite3.connect('coffee.sqlite')
        except sqlite3.DatabaseError as e:
            QMessageBox.critical(
                self, 
                "Ошибка БД", 
                f"Не удалось открыть базу данных:\n{e}"
            )
            sys.exit(1)
        
        # Добавляем кнопки для добавления и редактирования
        self.addButton = QPushButton("Добавить")
        self.editButton = QPushButton("Редактировать")
        self.deleteButton = QPushButton("Удалить")
        
        if hasattr(self, 'horizontalLayout'):
            self.horizontalLayout.addWidget(self.addButton)
            self.horizontalLayout.addWidget(self.editButton)
            self.horizontalLayout.addWidget(self.deleteButton)
        else:
            from PyQt6.QtWidgets import QHBoxLayout, QWidget
            button_widget = QWidget()
            button_layout = QHBoxLayout(button_widget)
            button_layout.addWidget(self.addButton)
            button_layout.addWidget(self.editButton)
            button_layout.addWidget(self.deleteButton)
            self.verticalLayout.insertWidget(1, button_widget)
        
        self.searchButton.clicked.connect(self.search_coffee)
        self.refreshButton.clicked.connect(self.load_all_coffee)
        self.addButton.clicked.connect(self.add_coffee)
        self.editButton.clicked.connect(self.edit_coffee)
        self.deleteButton.clicked.connect(self.delete_coffee)
        
        self.load_all_coffee()
    
    def load_all_coffee(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM coffee ORDER BY id')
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
            ORDER BY id
        ''', (f'%{search_text}%', f'%{search_text}%'))
        rows = cursor.fetchall()
        self.display_results(rows)
        self.statusBar().showMessage(f"Найдено записей: {len(rows)}")
    
    def add_coffee(self):
        dialog = AddEditCoffeeDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_all_coffee()
            self.statusBar().showMessage("Запись успешно добавлена")
    
    def edit_coffee(self):
        current_row = self.tableCoffee.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Предупреждение", 
                               "Пожалуйста, выберите запись для редактирования")
            return
        
        coffee_id = int(self.tableCoffee.item(current_row, 0).text())
        
        dialog = AddEditCoffeeDialog(self, coffee_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_all_coffee()
            self.statusBar().showMessage("Запись успешно обновлена")
    
    def delete_coffee(self):
        current_row = self.tableCoffee.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Предупреждение", 
                               "Пожалуйста, выберите запись для удаления")
            return
        
        coffee_id = int(self.tableCoffee.item(current_row, 0).text())
        coffee_name = self.tableCoffee.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, 
            "Подтверждение удаления",
            f"Вы действительно хотите удалить запись:\n'{coffee_name}'?\n\nЭто действие нельзя отменить.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM coffee WHERE id = ?', (coffee_id,))
            self.conn.commit()
            self.load_all_coffee()
    
    def display_results(self, rows):
        self.tableCoffee.setRowCount(len(rows))
        
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                if j == 5:
                    value = f"{value:.2f} ₽"
                self.tableCoffee.setItem(i, j, QTableWidgetItem(str(value)))
        
        self.tableCoffee.resizeColumnsToContents()
    
    def closeEvent(self, event):
        if hasattr(self, 'conn'):
            self.conn.close()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = CoffeeApp()
    window.show()
    sys.exit(app.exec())