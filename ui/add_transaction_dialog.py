from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QTextEdit,
    QPushButton,
    QMessageBox,
)
from services.transaction_service import get_categories, create_transaction


class AddTransactionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Добавить операцию')
        self.setFixedWidth(360)

        self.categories = get_categories()
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout()
        form_layout = QFormLayout()

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText('1000')
        form_layout.addRow('Сумма:', self.amount_input)

        self.type_input = QComboBox()
        self.type_input.addItems(['Доход', 'Расход'])
        form_layout.addRow('Тип:', self.type_input)

        self.category_input = QComboBox()
        for category in self.categories:
            self.category_input.addItem(category.name, category.id)
        form_layout.addRow('Категория:', self.category_input)

        self.description_input = QTextEdit()
        self.description_input.setFixedHeight(80)
        form_layout.addRow('Описание:', self.description_input)

        main_layout.addLayout(form_layout)

        save_button = QPushButton('Сохранить')
        save_button.clicked.connect(self._save_transaction)
        main_layout.addWidget(save_button)

        self.setLayout(main_layout)

    def _save_transaction(self):
        amount_text = self.amount_input.text().strip()
        if not amount_text:
            QMessageBox.warning(self, 'Ошибка', 'Введите сумму.')
            return

        try:
            amount = float(amount_text)
        except ValueError:
            QMessageBox.warning(self, 'Ошибка', 'Сумма должна быть числом.')
            return

        type_text = self.type_input.currentText()
        type_value = 'income' if type_text == 'Доход' else 'expense'
        category_id = self.category_input.currentData()
        description = self.description_input.toPlainText().strip()

        create_transaction(amount, type_value, category_id, description)
        self.accept()
