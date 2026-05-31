
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Iterator

FIELDNAMES = ["number", "datetime", "amount", "item_name"]
CSV_DELIMITER = ";"

class Entity:

    # инициализирует объект
    def __init__(self, number: int) -> None:
        self.number = number

    # проверяет и устанавливает значение атрибута
    def __setattr__(self, name: str, value) -> None:
        if name == "number":
            value = int(value)
            if value <= 0:
                raise ValueError("Номер должен быть положительным.")
        super().__setattr__(name, value)

class Receipt(Entity):

    # инициализирует объект
    def __init__(self, number: int, datetime_value: str | datetime, amount: float, item_name: str) -> None:
        super().__init__(number)
        self.datetime_value = datetime_value
        self.amount = amount
        self.item_name = item_name

    # проверяет и устанавливает значение атрибута
    def __setattr__(self, name: str, value) -> None:
        if name == "datetime_value":
            value = self.parse_datetime(value)
        elif name == "amount":
            value = float(value)
            if value < 0:
                raise ValueError("Сумма чека не может быть отрицательной.")
        elif name == "item_name":
            value = str(value).strip()
            if not value:
                raise ValueError("Наименование товара не должно быть пустым.")
        super().__setattr__(name, value)

    # возвращает строку для отладки объекта
    def __repr__(self) -> str:
        return (
            f"Receipt(number={self.number}, "
            f"datetime='{self.datetime_value:%Y-%m-%d %H:%M}', "
            f"amount={self.amount:.2f}, item_name='{self.item_name}')"
        )

    # преобразует строку в дату и время
    @staticmethod
    def parse_datetime(value: str | datetime) -> datetime:
        if isinstance(value, datetime):
            return value
        return datetime.strptime(str(value), "%Y-%m-%d %H:%M")

    # форматирует денежное значение
    @staticmethod
    def money_to_string(value: float) -> str:
        return f"{float(value):.2f} руб."

    # преобразует объект в словарь
    def to_dict(self) -> dict[str, str]:
        return {
            "number": str(self.number),
            "datetime": self.datetime_value.strftime("%Y-%m-%d %H:%M"),
            "amount": f"{self.amount:.2f}",
            "item_name": self.item_name,
        }

class ReceiptCollection:

    # инициализирует объект
    def __init__(self, receipts: list[Receipt] | None = None) -> None:
        self._receipts = receipts or []

    # возвращает итератор по коллекции
    def __iter__(self) -> Iterator[Receipt]:
        return iter(self._receipts)

    # возвращает элемент коллекции по индексу
    def __getitem__(self, index: int) -> Receipt:
        return self._receipts[index]

    # возвращает количество элементов коллекции
    def __len__(self) -> int:
        return len(self._receipts)

    # добавляет чек в коллекцию
    def add(self, receipt: Receipt) -> None:
        self._receipts.append(receipt)

    # сортирует коллекцию по названию товара
    def sorted_by_name(self) -> list[Receipt]:
        return sorted(self._receipts, key=lambda receipt: receipt.item_name.lower())

    # сортирует коллекцию по сумме
    def sorted_by_amount(self) -> list[Receipt]:
        return sorted(self._receipts, key=lambda receipt: receipt.amount)

    # генерирует чеки не меньше заданной суммы
    def generate_by_min_amount(self, min_amount: float) -> Iterator[Receipt]:
        for receipt in self._receipts:
            if receipt.amount >= min_amount:
                yield receipt

    # создает коллекцию из csv-файла
    @staticmethod
    def from_csv(filename: str | Path) -> "ReceiptCollection":
        collection = ReceiptCollection()
        with Path(filename).open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, delimiter=CSV_DELIMITER)
            for row in reader:
                collection.add(
                    Receipt(
                        number=int(row["number"]),
                        datetime_value=row["datetime"],
                        amount=float(row["amount"]),
                        item_name=row["item_name"],
                    )
                )
        return collection

    # сохраняет коллекцию в csv-файл
    def save_csv(self, filename: str | Path) -> None:
        with Path(filename).open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES, delimiter=CSV_DELIMITER)
            writer.writeheader()
            for receipt in self._receipts:
                writer.writerow(receipt.to_dict())
