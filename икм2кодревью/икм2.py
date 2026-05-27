import tkinter as tk
from tkinter import messagebox
import random
import itertools
from typing import Tuple, List


class BullsAndCows:
    """
    Основной класс игры "Быки и Коровы".
    Управляет логикой игры, графическим интерфейсом
    и ходами компьютера.
    """

    def __init__(self, root: tk.Tk) -> None:
        """
        Инициализация игры, создание интерфейса и
        начало игрового процесса.
        Args:
            root: Корневое окно Tkinter, в котором будет
            отображаться весь интерфейс игры.
        Returns:
            None
        """
        self.root = root
        self.root.title("Быки и Коровы")
        self.root.geometry("600x500")
        # Список для хранения ссылок на изображения, чтобы избежать
        # их удаления сборщиком мусора
        self.image_refs: List[tk.Label] = []
        try:
            original_bull = tk.PhotoImage(file="5606.gif")
            original_cow = tk.PhotoImage(file="polish-dancing-cow.gif")
            self.bull_img = self._resize_image(original_bull, 30, 30)
            self.cow_img = self._resize_image(original_cow, 30, 30)
            self.image_refs.extend([self.bull_img, self.cow_img])
        except Exception as e:
            messagebox.showerror(
                "Ошибка загрузки изображений",
                f"Не удалось загрузить изображения:\n{e}"
            )
            self.root.destroy()
            return
        # Логика игры
        self.digits = "0123456789"
        self.player_secret = ""
        self.computer_secret = self._generate_number()
        self.possible_numbers = list(itertools.permutations(self.digits, 4))
        self.current_player_guess: List[str] = []
        self.game_over = False
        self._setup_ui()

    def _resize_image(self, photo_image: tk.PhotoImage, width: int, height: int) -> tk.PhotoImage:
        """
        Создает уменьшенную копию изображения.
        Args:
            photo_image: Исходное изображение PhotoImage,
            которое нужно уменьшить.
            width: Требуемая ширина в пикселях.
            height: Требуемая высота в пикселях.
        Returns:
            Новое изображение PhotoImage с заданными
            пропорциями.
        """
        resized = photo_image.subsample(
            max(1, photo_image.width() // width),
            max(1, photo_image.height() // height)
        )
        return resized

    def _generate_number(self) -> str:
        """
        Генерирует случайное 4-значное число с уникальными цифрами.
        Returns:
            Строка из 4 уникальных цифр.
        """
        return "".join(random.sample(self.digits, 4))

    def _get_bulls_and_cows(self, secret: str,
                            guess: str) -> Tuple[int, int]:
        """
        Вычисляет количество быков и коров.
        Args:
            secret: Загаданное число (строка из 4 цифр).
            guess: Предположение (строка из 4 цифр).
        Returns:
            Кортеж из двух чисел(количество быков, количество коров).
        """
        bulls = sum(1 for s, g in zip(secret, guess) if s == g)
        cows = sum(1 for g in guess if g in secret) - bulls
        return bulls, cows

    def _insert_result_images(self, bulls: int, cows: int) -> None:
        """
        Вставляет в текстовый лог изображения быков и коров
        в зависимости от их количества.
        Args:
            bulls: Количество быков.
            cows: Количество коров.
        Returns:
            None
        """
        if bulls > 0:
            self.log_text.insert(tk.END, f"{bulls}×")
            bull_label = tk.Label(self.log_text, image=self.bull_img)
            self.image_refs.append(bull_label)
            self.log_text.window_create(tk.END, window=bull_label)
            self.log_text.insert(tk.END, " ")

        if cows > 0:
            self.log_text.insert(tk.END, f"{cows}×")
            cow_label = tk.Label(self.log_text, image=self.cow_img)
            self.image_refs.append(cow_label)
            self.log_text.window_create(tk.END, window=cow_label)
            self.log_text.insert(tk.END, " ")

    def _setup_ui(self) -> None:
        """
        Создает все элементы графического интерфейса:
        кнопки с цифрами, поле ввода предположения,
        кнопки управления и историю ходов.
        Returns:
            None
        """
        # Кнопки с цифрами
        self.btn_frame = tk.Frame(self.root)
        self.btn_frame.pack(pady=10)
        self.digit_buttons = {}
        for i in range(10):
            btn = tk.Button(
                self.btn_frame, text=str(i), width=5, height=2,
                command=lambda x=i: self._press_digit(x)
            )
            btn.grid(row=i // 5, column=i % 5, padx=2, pady=2)
            self.digit_buttons[i] = btn
        # Поле текущего ввода игрока
        self.guess_label = tk.Label(
            self.root, text="Ваше число: ____", font=("Arial", 14)
        )
        self.guess_label.pack()
        # Кнопки действий
        self.action_frame = tk.Frame(self.root)
        self.action_frame.pack(pady=5)
        self.submit_btn = tk.Button(
            self.action_frame, text="Сделать ход", command=self._player_turn
        )
        self.submit_btn.pack(side=tk.LEFT, padx=5)
        self.clear_btn = tk.Button(
            self.action_frame, text="Сброс", command=self._clear_guess
        )
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        # История ходов
        self.log_text = tk.Text(self.root, height=15, width=70)
        self.log_text.pack(pady=10)
        self.log_text.insert(tk.END, "Игра началась! "
                                     "Загадайте 4-значное число.\n")
        self._ask_player_secret()

    def _ask_player_secret(self) -> None:
        """
        Открывает диалоговое окно для ввода секретного числа игроком.
        Валидирует ввод и сохраняет число.
        Returns:
            None
        """

        def save_secret():
            """Сохраняет секретное число игрока, если оно валидно."""
            val = "".join(self.secret_input)
            if len(val) == 4 and len(set(val)) == 4:
                self.player_secret = val
                top.destroy()
            else:
                messagebox.showerror("Ошибка", "Введите 4 РАЗНЫЕ цифры!")

        def press_secret_digit(num):
            """
            Добавляет цифру в секретное число.
            Args:
                num: Цифра, которую нажал игрок.
            """
            if len(self.secret_input) < 4:
                if str(num) not in self.secret_input:
                    self.secret_input.append(str(num))
                    update_secret_display()
                    secret_digit_buttons[num].config(state=tk.DISABLED)

        def clear_secret_input():
            """Очищает поле ввода секретного числа."""
            self.secret_input = []
            update_secret_display()
            for btn in secret_digit_buttons.values():
                btn.config(state=tk.NORMAL)

        def update_secret_display():
            """Обновляет текст на экране с вводимым числом."""
            display = "".join(self.secret_input).ljust(4, "_")
            secret_display_label.config(text=f"Ваше число: {display}")

        top = tk.Toplevel(self.root)
        top.title("Ваш секретик")
        top.geometry("400x400")
        self.secret_input = []
        tk.Label(top, text="Загадайте число:", font=("Arial", 12)).pack(pady=10)
        secret_display_label = tk.Label(
            top, text="Ваше число: ____", font=("Arial", 16, "bold")
        )
        secret_display_label.pack(pady=10)
        secret_btn_frame = tk.Frame(top)
        secret_btn_frame.pack(pady=10)
        secret_digit_buttons = {}
        for i in range(10):
            btn = tk.Button(
                secret_btn_frame, text=str(i), width=4, height=2,
                font=("Arial", 12),
                command=lambda x=i: press_secret_digit(x)
            )
            btn.grid(row=i // 5, column=i % 5, padx=3, pady=3)
            secret_digit_buttons[i] = btn
        secret_control_frame = tk.Frame(top)
        secret_control_frame.pack(pady=10)
        clear_secret_btn = tk.Button(
            secret_control_frame, text="Очистить", width=10,
            command=clear_secret_input
        )
        clear_secret_btn.pack(side=tk.LEFT, padx=5)
        ok_secret_btn = tk.Button(
            secret_control_frame, text="ОК", width=10, command=save_secret
        )
        ok_secret_btn.pack(side=tk.LEFT, padx=5)
        tk.Label(
            top, text="Нажмите 4 разные цифры для загадывания числа",
            font=("Arial", 10), fg="gray"
        ).pack(pady=10)
        top.grab_set()

    def _press_digit(self, num: int) -> None:
        """
        Обрабатывает нажатие кнопки с цифрой для ввода предположения.
        Добавляет цифру в текущую догадку и блокирует кнопку.
        Args:
            num: Цифра, нажатая игроком.
        Returns:
            None
        """
        if len(self.current_player_guess) < 4:
            self.current_player_guess.append(str(num))
            self.digit_buttons[num].config(state=tk.DISABLED)
            self._update_guess_label()

    def _clear_guess(self) -> None:
        """
        Очищает текущий ввод предположения игрока.
        Разблокирует все кнопки с цифрами.
        Returns:
            None
        """
        self.current_player_guess = []
        for btn in self.digit_buttons.values():
            btn.config(state=tk.NORMAL)
        self._update_guess_label()

    def _update_guess_label(self) -> None:
        """
        Обновляет визуальное отображение вводимого числа.
        Показывает введенные цифры и нижние подчеркивания
        для пустых позиций.
        Returns:
            None
        """
        display = "".join(self.current_player_guess).ljust(4, "_")
        self.guess_label.config(text=f"Ваше число: {display}")

    def _player_turn(self) -> None:
        """
        Выполняет ход игрока: проверяет предположение и отображает
        результат в логе. При угадывании объявляет победу.
        Returns:
            None
        """
        if self.game_over:
            return
        guess = "".join(self.current_player_guess)
        if len(guess) < 4:
            messagebox.showwarning("Внимание", "Введите 4 цифры!")
            return
        bulls, cows = self._get_bulls_and_cows(self.computer_secret, guess)
        self.log_text.insert(tk.END, f"Вы: {guess} -> ")
        self._insert_result_images(bulls, cows)
        self.log_text.insert(tk.END, "\n")
        if bulls == 4:
            messagebox.showinfo("Победа!", "Вы угадали число компьютера!")
            self.game_over = True
        else:
            self._clear_guess()
            self.root.after(500, self._computer_turn)

    def _computer_turn(self) -> None:
        """
        Выполняет ход компьютера, используя стратегию фильтрации
        возможных чисел (алгоритм Кнута).
        Первый ход всегда "0123", затем выбирает случайное число
        из оставшихся возможных и фильтрует список.
        Returns:
            None
        """
        if self.game_over or not self.possible_numbers:
            return
        if not hasattr(self, 'computer_first_move_done'):
            cp_guess = "0123"
            self.computer_first_move_done = True
        else:
            cp_guess_tuple = random.choice(self.possible_numbers)
            cp_guess = "".join(cp_guess_tuple)
        bulls, cows = self._get_bulls_and_cows(self.player_secret, cp_guess)
        self.log_text.insert(tk.END, f"Компьютер: {cp_guess} -> ")
        self._insert_result_images(bulls, cows)
        self.log_text.insert(tk.END, "\n")
        self.log_text.see(tk.END)
        if bulls == 4:
            messagebox.showinfo(
                "Поражение",
                f"Компьютер угадал число {cp_guess}!\n"
                f"Число компьютера было: {self.computer_secret}"
            )
            self.game_over = True
            return
        # Фильтрация оставшихся возможных чисел
        self.possible_numbers = [
            num for num in self.possible_numbers
            if self._get_bulls_and_cows("".join(num), cp_guess) == (bulls, cows)
        ]


if __name__ == "__main__":
    root = tk.Tk()
    app = BullsAndCows(root)
    root.mainloop()