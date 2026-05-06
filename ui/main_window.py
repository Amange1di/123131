from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
)
from PyQt6.QtCore import Qt
from services.transaction_service import (
    get_all_transactions,
    delete_transaction,
    get_balance,
    get_categories,
)
from .add_transaction_dialog import AddTransactionDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Personal Finance Tracker')
        self.resize(760, 520)

        self.categories = get_categories()
        self._setup_ui()
        self._refresh_transactions()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout()

        header_layout = QHBoxLayout()
        self.balance_label = QLabel('Баланс: 0.00')
        self.balance_label.setStyleSheet('font-weight: bold; font-size: 16px;')
        header_layout.addWidget(self.balance_label)
        header_layout.addStretch()

        self.filter_type = QComboBox()
        self.filter_type.addItem('Все', None)
        self.filter_type.addItem('Доходы', 'income')
        self.filter_type.addItem('Расходы', 'expense')
        self.filter_type.currentIndexChanged.connect(self._refresh_transactions)
        header_layout.addWidget(QLabel('Тип:'))
        header_layout.addWidget(self.filter_type)

        self.filter_category = QComboBox()
        self.filter_category.addItem('Все категории', None)
        for category in self.categories:
            self.filter_category.addItem(category.name, category.id)
        self.filter_category.currentIndexChanged.connect(self._refresh_transactions)
        header_layout.addWidget(QLabel('Категория:'))
        header_layout.addWidget(self.filter_category)

        main_layout.addLayout(header_layout)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(['Дата', 'Сумма', 'Тип', 'Категория', 'Описание'])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setColumnWidth(0, 150)
        self.table.setColumnWidth(1, 100)
        self.table.setColumnWidth(2, 100)
        self.table.setColumnWidth(3, 160)
        self.table.setColumnWidth(4, 220)
        main_layout.addWidget(self.table)

        action_layout = QHBoxLayout()
        add_button = QPushButton('Добавить запись')
        add_button.clicked.connect(self._open_add_dialog)
        action_layout.addWidget(add_button)

        delete_button = QPushButton('Удалить запись')
        delete_button.clicked.connect(self._delete_selected_transaction)
        action_layout.addWidget(delete_button)

        action_layout.addStretch()
        main_layout.addLayout(action_layout)

        central.setLayout(main_layout)

    def _refresh_transactions(self):
        type_filter = self.filter_type.currentData()
        category_id = self.filter_category.currentData()
        transactions = get_all_transactions(type_filter=type_filter, category_id=category_id)

        self.table.setRowCount(0)
        for transaction in transactions:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(transaction.created_at.strftime('%Y-%m-%d %H:%M')))
            self.table.setItem(row, 1, QTableWidgetItem(f"{transaction.amount:.2f}"))
            self.table.setItem(row, 2, QTableWidgetItem('Доход' if transaction.type == 'income' else 'Расход'))
            self.table.setItem(row, 3, QTableWidgetItem(transaction.category.name if transaction.category else ''))
            self.table.setItem(row, 4, QTableWidgetItem(transaction.description or ''))
            self.table.item(row, 0).setData(Qt.ItemDataRole.UserRole, transaction.id)

        self._update_balance()

    def _update_balance(self):
        balance = get_balance()
        self.balance_label.setText(f'Баланс: {balance:.2f}')
        self.balance_label.setStyleSheet(
            'font-weight: bold; font-size: 16px; ' +
            ('color: green;' if balance >= 0 else 'color: red;')
        )

    def _open_add_dialog(self):
        dialog = AddTransactionDialog(self)
        if dialog.exec():
            self.categories = get_categories()
            self._refresh_transactions()

    def _delete_selected_transaction(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Ошибка', 'Выберите запись для удаления.')
            return

        row = selected[0].row()
        transaction_id = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        if not transaction_id:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось определить запись.')
            return

        result = QMessageBox.question(
            self,
            'Подтвердите удаление',
            'Удалить выбранную запись?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if result == QMessageBox.StandardButton.Yes:
            deleted = delete_transaction(transaction_id)
            if deleted:
                self._refresh_transactions()
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось удалить запись.')
