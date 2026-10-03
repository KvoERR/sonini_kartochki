import flet as ft
from backend import TermStorage, GameSession


class TermTrainerUI:
    def __init__(self, page: ft.Page, storage: TermStorage):
        self.page = page
        self.storage = storage
        self.game = GameSession(storage)
        self._setup_page()

    def _setup_page(self):
        self.page.title = "Тренажёр терминов"
        self.page.padding = 20
        self.page.scroll = ft.ScrollMode.AUTO

    # --- Меню ---
    def show_menu(self, e=None):
        self.page.controls.clear()
        self.page.add(
            ft.Text("📚 Тренажёр терминов", size=26, weight=ft.FontWeight.BOLD),
            ft.Button("🎮 Сыграть", on_click=self.show_game, width=250),
            ft.Button("➕ Добавить термин", on_click=self.show_add, width=250),
            ft.Button("📋 Все термины", on_click=self.show_all, width=250),
            ft.Button("🚪 Выход", on_click=lambda e: self.page.window.close(), width=250),
        )
        self.page.update()

    # --- Игра ---
    def show_game(self, e=None):
        if self.storage.is_empty():
            self.page.controls.clear()
            self.page.add(
                ft.Text("Список терминов пуст. Добавьте термины."),
                ft.Button("← Назад", on_click=self.show_menu),
            )
            self.page.update()
            return

        term_text = ft.Text(size=22, weight=ft.FontWeight.BOLD)
        answer_text = ft.Text(size=18, color=ft.Colors.GREEN)

        def next_term(e=None):
            result = self.game.next_term()
            term_text.value = f"Термин: {result[0]}" if result else ""
            answer_text.value = ""
            self.page.update()

        def reveal(e=None):
            answer = self.game.reveal()
            if answer:
                answer_text.value = f"✓ Ответ: {answer}"
                self.page.update()

        self.page.controls.clear()
        self.page.add(
            ft.Text("Игра началась!", size=24, weight=ft.FontWeight.BOLD),
            term_text,
            ft.Row([
                ft.Button("Показать ответ", on_click=reveal),
                ft.Button("Следующий", on_click=next_term),
            ]),
            answer_text,
            ft.Button("← Назад", on_click=self.show_menu),
        )
        next_term()

    # --- Добавление ---
    def show_add(self, e=None):
        term_field = ft.TextField(label="Термин", autofocus=True)
        meaning_field = ft.TextField(label="Значение")
        msg = ft.Text()

        def save(e=None):
            ok = self.storage.add(term_field.value or "", meaning_field.value or "")
            if ok:
                msg.color = ft.Colors.GREEN
                msg.value = f"Термин «{term_field.value.strip()}» сохранён!"
                term_field.value = ""
                meaning_field.value = ""
            else:
                msg.color = ft.Colors.RED
                msg.value = "Оба поля должны быть заполнены."
            self.page.update()

        self.page.controls.clear()
        self.page.add(
            ft.Text("Добавить термин", size=24, weight=ft.FontWeight.BOLD),
            term_field,
            meaning_field,
            ft.Row([
                ft.Button("Сохранить", on_click=save),
                ft.Button("← Назад", on_click=self.show_menu),
            ]),
            msg,
        )
        self.page.update()

    # --- Просмотр ---
    def _render_all_terms(self, terms_ctrl: ft.Column, msg_ctrl: ft.Text):
        self.page.controls.clear()
        self.page.add(ft.Text("Все термины", size=24, weight=ft.FontWeight.BOLD))
        terms = self.storage.all()
        if not terms:
            self.page.add(ft.Text("Список пуст."))
        else:
            for t, m in terms.items():
                row = ft.Row([
                    ft.Text(f"{t}: {m}", selectable=True, expand=True),
                    ft.IconButton(ft.Icons.DELETE_FOREVER, tooltip="Удалить", on_click=lambda e, term=t: self._delete_term(e, term)),
                ])
                terms_ctrl.controls.append(row)
            self.page.add(terms_ctrl)
        self.page.add(ft.Button("← Назад", on_click=self.show_menu))
        self.page.add(msg_ctrl)
        self.page.update()

    def _delete_term(self, e, term):
        if self.storage.delete(term):
            self.msg.value = f"Термин «{term}» удалён"
            self.msg.color = ft.Colors.GREEN
        else:
            self.msg.value = "Термин не найден."
            self.msg.color = ft.Colors.RED
        self.page.controls.clear()
        terms_list = ft.Column(wrap=True, spacing=8)
        self._render_all_terms(terms_list, self.msg)

    def show_all(self, e=None):
        self.page.controls.clear()
        terms_list = ft.Column(wrap=True, spacing=8)
        self.msg = ft.Text()
        self._render_all_terms(terms_list, self.msg)
