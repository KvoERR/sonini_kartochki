import json
import os
import keyboard
import time
from random import randint, shuffle

DATA_FILE = "data.json"


def load_terms():
    """Загружает термины из JSON-файла."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("terms", {})
    return {}


def save_terms(terms):
    """Сохраняет термины в JSON-файл."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"terms": terms}, f, ensure_ascii=False, indent=4)


def play_game():
    """Рандомный термин. Enter — показать ответ, Esc — выход."""
    terms = load_terms()

    if not terms:
        print("Список терминов пуст. Добавьте термины перед игрой.")
        return

    term_list = list(terms.items())
    all_meanings = list(terms.values())

    print("\nИгра началась! Enter — следующий термин, Esc — выход.\n")

    while True:
        index = randint(0, len(term_list) - 1)
        term, correct_meaning = term_list[index]

        print(f"Термин: {term}")
        print("— Enter — ответ | end — выход —")

        if input() == "end":
            print("Игра окончена!")
            return

        print(f"✓ Ответ: {correct_meaning}\n")



def add_term():
    """Добавляет новый термин и сохраняет его в JSON."""
    terms = load_terms()

    t = input("Введите термин: ").strip()
    if not t:
        print("Термин не может быть пустым.")
        return

    if t in terms:
        print(f"Термин '{t}' уже существует. Обновляю значение.")

    m = input(f"Введите значение для {t}: ").strip()
    if not m:
        print("Значение не может быть пустым.")
        return

    terms[t] = m
    save_terms(terms)
    print(f"Термин '{t}' добавлен!")


def show_terms():
    """Показывает все сохраненные термины."""
    terms = load_terms()

    if not terms:
        print("Список терминов пуст.")
        return

    print("\nВсе термины:")
    print("-" * 40)
    for term, meaning in terms.items():
        print(f"  {term}: {meaning}")
    print("-" * 40)


if __name__ == "__main__":
    while True:
        print("\nВыберите действие:")
        print("1. Сыграть")
        print("2. Добавить термин")
        print("3. Посмотреть все термины")
        print("0. Выход")

        choice = input().strip()

        if choice == '1':
            play_game()
        elif choice == '2':
            add_term()
        elif choice == '3':
            show_terms()
        elif choice == '0':
            print("Будем рады видеть вас снова!")
            break
        else:
            print("Неверный выбор. Попробуйте снова.")
