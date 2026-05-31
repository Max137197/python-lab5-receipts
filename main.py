
from __future__ import annotations

from models import Receipt, ReceiptCollection

DATA_FILE = "data.csv"

# выводит чеки в табличном виде
def print_receipts(title: str, receipts) -> None:
    print(f"\n{title}")
    print("-" * 70)
    for receipt in receipts:
        print(
            f"№{receipt.number:<3} | "
            f"{receipt.datetime_value:%Y-%m-%d %H:%M} | "
            f"{Receipt.money_to_string(receipt.amount):>12} | "
            f"{receipt.item_name}"
        )

# запускает выполнение программы
def main() -> None:
    collection = ReceiptCollection.from_csv(DATA_FILE)

    print_receipts("Все чеки", collection)
    print_receipts("Сортировка по наименованию", collection.sorted_by_name())
    print_receipts("Сортировка по сумме", collection.sorted_by_amount())
    print_receipts("Генератор: чеки от 300 рублей", collection.generate_by_min_amount(300))

    print("\nДоступ по индексу collection[0]:")
    print(collection[0])

    new_receipt = Receipt(7, "2026-05-06 13:20", 455.25, "Fruit")
    collection.add(new_receipt)
    collection.save_csv("data_updated.csv")
    print("\nДобавлен чек, обновленные данные сохранены в data_updated.csv")

if __name__ == "__main__":
    main()

# start application
