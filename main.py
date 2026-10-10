import flet as ft
from backend import TermStorage
from ui import TermTrainerUI


async def main(page: ft.Page):
    prefs = ft.SharedPreferences()
    page.services.append(prefs)
    storage = TermStorage(prefs)
    app = TermTrainerUI(page, storage)
    await app.show_menu()


if __name__ == "__main__":
    ft.run(main, view=ft.AppView.WEB_BROWSER)