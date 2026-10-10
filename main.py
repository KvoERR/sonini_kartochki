import flet as ft
from backend import TermStorage
from ui import TermTrainerUI


def main(page: ft.Page):
    storage = TermStorage("data.json")
    app = TermTrainerUI(page, storage)
    app.show_menu()


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, name="term-trainer")