import flet as ft
from backend import TermStorage, GameSession


class TermTrainerUI:
    def __init__(self, page: ft.Page, storage: TermStorage):
        self.page = page
        self.storage = storage
        self.game = GameSession(storage)
        self.msg = ft.Text()
        self._setup_page()

    def _setup_page(self):
        self.page.title = "Тренажёр терминов"
        self.page.padding = 20
        self.page.scroll = ft.ScrollMode.AUTO
        self.page.theme_mode = ft.ThemeMode.LIGHT

    def _responsive_padding(self):
        """Адаптивные отступы в зависимости от ширины экрана."""
        width = self.page.window.width if hasattr(self.page.window, 'width') else self.page.width
        if width is None:
            width = 800
        if width < 600:
            return ft.Padding.symmetric(horizontal=12, vertical=16)
        return ft.Padding.symmetric(horizontal=24, vertical=20)

    def _responsive_title_size(self):
        """Адаптивный размер заголовка."""
        width = self.page.window.width if hasattr(self.page.window, 'width') else self.page.width
        if width is None:
            width = 800
        if width < 600:
            return 22
        return 26

    def _responsive_game_title_size(self):
        """Адаптивный размер заголовка игры."""
        width = self.page.window.width if hasattr(self.page.window, 'width') else self.page.width
        if width is None:
            width = 800
        if width < 600:
            return 20
        return 24

    # --- Утилиты ---
    def _wide_button(self, text: str, on_click, icon: str = ""):
        """Кнопка с крупным текстом. Растягивается через Column(STRETCH)."""
        return ft.Button(
            content=ft.Text(f"{icon} {text}" if icon else text, size=16),
            on_click=on_click,
            height=56,
        )

    def _menu_column(self, buttons: list) -> ft.Column:
        """Колонка кнопок, растянутых по ширине."""
        return ft.Column(
            buttons,
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    # --- Меню ---
    def show_menu(self, e=None):
        self.page.controls.clear()
        self.page.add(
            ft.Container(
                content=ft.Text(
                    "📚 Тренажёр терминов",
                    size=self._responsive_title_size(),
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=self._responsive_padding(),
            ),
            ft.Container(height=16),
            ft.Container(
                content=self._menu_column([
                    self._wide_button("Сыграть", self.show_game, "🎮"),
                    self._wide_button("Добавить термин", self.show_add, "➕"),
                    self._wide_button("Все термины", self.show_all, "📋"),
                    self._wide_button("Выход", self.show_menu, "🚪"),
                ]),
                padding=self._responsive_padding(),
                width=400 if self.page.window.width and self.page.window.width > 600 else None,
            ),
        )
        self.page.update()

    # --- Игра ---
    def show_game(self, e=None):
        if self.storage.is_empty():
            self.page.controls.clear()
            self.page.add(
                ft.Container(
                    content=ft.Text(
                        "Список терминов пуст. Добавьте термины.",
                        text_align=ft.TextAlign.CENTER,
                    ),
                    padding=self._responsive_padding(),
                ),
                ft.Container(height=16),
                ft.Container(
                    content=self._menu_column([
                        self._wide_button("← Назад", self.show_menu),
                    ]),
                    padding=self._responsive_padding(),
                    width=300 if self.page.window.width and self.page.window.width > 600 else None,
                ),
            )
            self.page.update()
            return

        term_text = ft.Text(
            size=22,
            weight=ft.FontWeight.BOLD,
            selectable=True,
            text_align=ft.TextAlign.CENTER,
        )
        answer_text = ft.Text(
            size=18,
            color=ft.Colors.GREEN,
            selectable=True,
            text_align=ft.TextAlign.CENTER,
        )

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
            ft.Container(
                content=ft.Text(
                    "Игра началась!",
                    size=self._responsive_game_title_size(),
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=self._responsive_padding(),
            ),
            ft.Container(term_text, margin=ft.Margin(top=24, bottom=16)),
            ft.Container(
                content=self._menu_column([
                    self._wide_button("Показать ответ", reveal),
                    self._wide_button("Следующий", next_term),
                ]),
                padding=self._responsive_padding(),
                width=350 if self.page.window.width and self.page.window.width > 600 else None,
            ),
            ft.Container(answer_text, margin=ft.Margin(top=16, bottom=16)),
            ft.Container(
                content=self._menu_column([
                    self._wide_button("← Назад", self.show_menu),
                ]),
                padding=self._responsive_padding(),
                width=300 if self.page.window.width and self.page.window.width > 600 else None,
            ),
        )
        next_term()

    # --- Добавление ---
    def show_add(self, e=None):
        term_field = ft.TextField(label="Термин")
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
            ft.Container(
                content=ft.Text(
                    "Добавить термин",
                    size=self._responsive_title_size(),
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=self._responsive_padding(),
            ),
            ft.Container(height=16),
            ft.Container(
                content=ft.Column([
                    term_field,
                    ft.Container(height=8),
                    meaning_field,
                    ft.Container(height=16),
                    self._menu_column([
                        self._wide_button("Сохранить", save),
                        self._wide_button("← Назад", self.show_menu),
                    ]),
                    ft.Container(msg, margin=ft.Margin(top=12)),
                ], spacing=0),
                padding=self._responsive_padding(),
                width=400 if self.page.window.width and self.page.window.width > 600 else None,
            ),
        )
        self.page.update()

    # --- Просмотр ---
    def _render_all_terms(self, terms_ctrl: ft.Column, msg_ctrl: ft.Text):
        self.page.controls.clear()
        self.page.add(
            ft.Container(
                content=ft.Text(
                    "Все термины",
                    size=self._responsive_title_size(),
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=self._responsive_padding(),
            ),
            ft.Container(height=16),
        )
        terms = self.storage.all()
        if not terms:
            self.page.add(
                ft.Container(
                    content=ft.Text("Список пуст.", text_align=ft.TextAlign.CENTER),
                    padding=self._responsive_padding(),
                )
            )
        else:
            for t, m in terms.items():
                row = ft.Container(
                    content=ft.Row(
                        [
                            ft.Text(
                                f"{t}: {m}",
                                selectable=True,
                                expand=True,
                                size=14,
                            ),
                            ft.IconButton(
                                ft.Icons.DELETE_FOREVER,
                                tooltip="Удалить",
                                icon_size=26,
                                icon_color=ft.Colors.RED,
                                on_click=lambda e, term=t, msg=msg_ctrl: self._delete_term(
                                    e, term, msg
                                ),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    border=ft.Border.all(1, "#ddd"),
                    border_radius=8,
                    padding=ft.Padding.symmetric(horizontal=12, vertical=10),
                    margin=ft.Margin(bottom=8),
                )
                terms_ctrl.controls.append(row)
            self.page.add(
                ft.Container(
                    content=terms_ctrl,
                    expand=True,
                    padding=ft.Padding.symmetric(vertical=8),
                )
            )
        self.page.add(
            ft.Container(height=16),
            ft.Container(
                content=self._menu_column([
                    self._wide_button("← Назад", self.show_menu),
                    self._wide_button("➕ Добавить", self.show_add),
                ]),
                padding=self._responsive_padding(),
                width=400 if self.page.window.width and self.page.window.width > 600 else None,
            ),
            ft.Container(msg_ctrl, margin=ft.Margin(top=12)),
        )
        self.page.update()

    def _delete_term(self, e, term, msg_ctrl):
        if self.storage.delete(term):
            msg_ctrl.value = f"Термин «{term}» удалён"
            msg_ctrl.color = ft.Colors.GREEN
        else:
            msg_ctrl.value = "Термин не найден."
            msg_ctrl.color = ft.Colors.RED
        terms_list = ft.Column(wrap=True, spacing=8)
        self._render_all_terms(terms_list, msg_ctrl)

    def show_all(self, e=None):
        terms_list = ft.Column(wrap=True, spacing=8)
        self._render_all_terms(terms_list, self.msg)