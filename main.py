import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk


class WatermarkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WaterStamp by Muz_Struzhka v0.1")
        self.root.iconbitmap("logo_waterstamp.ico")

        # Открытие окна программы по определенной позиции
        window_width, window_height = 1200, 960
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()

        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2 - 20

        root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.photo_image = None
        self.photo_tk = None
        self.watermark_image = None
        self.result_image = None
        self.opacity = 100
        self.watermark_scale = 0.3
        self.watermark_position = None
        self.display_width = 0
        self.display_height = 0

        # Фон всего окна
        self.root.configure(bg="#646868")

        # Панель управления (все элементы в одну линию)
        control_frame = tk.Frame(root, bg="#646868")
        control_frame.pack(pady=10, fill=tk.X)

        # Логотип
        self.logo_img = Image.open("logo_waterstamp.png")  # или .ico
        self.logo_img.thumbnail((80, 80))  # размер под панель
        self.logo_tk = ImageTk.PhotoImage(self.logo_img)
        self.logo_label = tk.Label(control_frame, image=self.logo_tk, bg="#646868")
        self.logo_label.pack(side=tk.LEFT, padx=5)

        # Кнопка: Открыть фото
        self.btn_open_photo = tk.Button(
            control_frame,
            text="Открыть фото",
            command=self.open_photo,
            height=3,
            width=15,
            font=("Tahoma", 11, "bold"),
            bg="#2D3D3F",
            fg="white"
        )
        self.btn_open_photo.pack(side=tk.LEFT, padx=5)

        # Кнопка: Выбрать водяной знак
        self.btn_open_watermark = tk.Button(
            control_frame,
            text="Выбрать\nводяной знак",
            command=self.open_watermark,
            height=3,
            width=15,
            font=("Tahoma", 11, "bold"),
            bg="#2D3D3F",
            fg="white"
        )
        self.btn_open_watermark.pack(side=tk.LEFT, padx=5)

        # Ползунок прозрачности
        self.opacity_scale = tk.Scale(
            control_frame,
            from_=1, to=100,
            orient=tk.HORIZONTAL,
            label="          Прозрачность",
            length=200,
            font=("Segoe UI", 11, "bold"),
            bg="#2D3D3F",
            fg="white",
            highlightthickness=0,
            command=lambda v: setattr(self, 'opacity', int(v))
        )
        self.opacity_scale.set(100)
        self.opacity_scale.pack(side=tk.LEFT, padx=5)

        # Кнопка: Увеличить водяной знак
        self.btn_watermark_bigger = tk.Button(
            control_frame,
            text="➕",
            command=self.watermark_bigger,
            height=3,
            width=5,
            font=("Tahoma", 11, "bold"),
            bg="#2D3D3F",
            fg="white"
        )
        self.btn_watermark_bigger.pack(side=tk.LEFT, padx=2)

        # Кнопка: Уменьшить водяной знак
        self.btn_watermark_smaller = tk.Button(
            control_frame,
            text="➖",
            command=self.watermark_smaller,
            height=3,
            width=5,
            font=("Tahoma", 11, "bold"),
            bg="#2D3D3F",
            fg="white"
        )
        self.btn_watermark_smaller.pack(side=tk.LEFT, padx=2)

        # Сброс позиции и размера водяного знака
        self.btn_reset = tk.Button(
            control_frame,
            text="↺ Сброс",
            command=self.reset_watermark,
            height=3,
            width=15,
            font=("Tahoma", 11, "bold"),
            bg="#2D3D3F",
            fg="white"
        )
        self.btn_reset.pack(side=tk.LEFT, padx=5)

        # Кнопка: Инверсия
        self.btn_invert_watermark = tk.Button(
            control_frame,
            text="Инвертировать\nводяной знак",
            command=self.invert_watermark,
            height=3,
            width=15,
            font=("Tahoma", 11, "bold"),
            bg="#2D3D3F",
            fg="white"
        )
        self.btn_invert_watermark.pack(side=tk.LEFT, padx=5)

        # Кнопка: Сохранить
        self.btn_save = tk.Button(
            control_frame,
            text="💾 Сохранить как",
            command=self.save_image,
            height=3,
            width=15,
            font=("Tahoma", 11, "bold"),
            bg="#2D3D3F",
            fg="white"
        )
        self.btn_save.pack(side=tk.LEFT, padx=5)

        # При отпускании ползунка — обновляем предпросмотр
        self.opacity_scale.bind("<ButtonRelease-1>", self.update_preview)

        # Разделитель (линия)
        separator = tk.Frame(root, height=2, bg="#2D3D3F")
        separator.pack(fill=tk.X, padx=20, pady=5)

        # Метка для отображения фото
        self.label_photo = tk.Label(root, bg="#646868")
        self.label_photo.pack(pady=10)
        self.label_photo.bind("<Button-1>", self.on_photo_click)


    def open_photo(self):
        """Открывает диалог выбора изображения.
            Загружает фото, исправляет ориентацию и отображает его.
            Если водяной знак уже загружен — сразу накладывает его.
            """
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[("Изображения", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )

        if not file_path:
            return

        self.photo_image = Image.open(file_path)
        self.photo_image = self.fix_orientation(self.photo_image)
        self.show_image(self.photo_image)

        # Если водяной знак уже загружен — сразу накладываем
        if self.watermark_image is not None:
            self.apply_watermark()

    def fix_orientation(self, img):
        """Исправляет ориентацию изображения на основе EXIF-данных.
            Поворачивает фото, если оно было снято в портретной ориентации.
            Возвращает исправленное изображение.
            """
        try:
            exif = img._getexif()
            if exif:
                orientation = exif.get(0x0112)
                if orientation == 3:
                    img = img.rotate(180, expand=True)
                elif orientation == 6:
                    img = img.rotate(270, expand=True)
                elif orientation == 8:
                    img = img.rotate(90, expand=True)
        except (AttributeError, KeyError, IndexError, TypeError):
            pass
        return img

    def show_image(self, img):
        """Отображает изображение на экране.
            Масштабирует его для вписывания в область просмотра.
            Сохраняет размеры для последующих кликов.
            """
        img_copy = img.copy()
        img_copy.thumbnail((1024, 800))
        self.photo_tk = ImageTk.PhotoImage(img_copy)
        self.label_photo.config(image=self.photo_tk)
        self.label_photo.image = self.photo_tk

        # Обновляем размеры для кликов
        self.display_width = img_copy.width
        self.display_height = img_copy.height

    def open_watermark(self):
        """Открывает диалог выбора PNG-файла с прозрачностью.
            Загружает водяной знак и сразу накладывает его на фото (если фото загружено).
            """
        file_path = filedialog.askopenfilename(
            title="Выберите водяной знак (PNG с прозрачностью)",
            filetypes=[("PNG изображения", "*.png")]
        )

        if not file_path:
            return

        self.watermark_image = Image.open(file_path).convert("RGBA")
        print("Водяной знак загружен")

        # Сразу накладываем на фото
        if self.photo_image is not None:
            self.apply_watermark()

    def update_preview(self, event=None):
        """Обновляет предпросмотр при отпускании ползунка прозрачности.
    Переприменяет водяной знак с новым значением прозрачности.
    """
        if self.photo_image is not None and self.watermark_image is not None:
            self.apply_watermark()

    def apply_watermark(self):
        """Накладывает водяной знак на фото.
            Учитывает прозрачность, масштаб и позицию (клик или правый нижний угол).
            Сохраняет результат в self.result_image.
            """
        if self.photo_image is None or self.watermark_image is None:
            return

        result = self.photo_image.copy().convert("RGBA")

        # Масштабируем
        new_width = int(self.photo_image.width * self.watermark_scale)
        new_height = int(self.watermark_image.height * (new_width / self.watermark_image.width))
        watermark_resized = self.watermark_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Прозрачность
        opacity_factor = self.opacity / 100.0
        r, g, b, a = watermark_resized.split()
        a = a.point(lambda p: int(p * opacity_factor))
        watermark_resized = Image.merge("RGBA", (r, g, b, a))

        # Позиция
        if self.watermark_position:
            x, y = self.watermark_position
            # Смещаем так, чтобы центр знака был в точке
            x = x - watermark_resized.width // 2
            y = y - watermark_resized.height // 2
        else:
            x = result.width - watermark_resized.width - 20
            y = result.height - watermark_resized.height - 20

        result.paste(watermark_resized, (x, y), watermark_resized)

        self.result_image = result
        self.show_image(result)
        print("Водяной знак наложен")

    def watermark_bigger(self):
        """Увеличивает размер водяного знака.
            Переприменяет знак с новым размером.
            """
        if self.watermark_image is None or self.photo_image is None:
            print("Сначала загрузите фото и водяной знак")
            return

        # Увеличиваем размер
        self.watermark_scale = min(2.0, self.watermark_scale + 0.02)
        self.apply_watermark()

    def watermark_smaller(self):
        """Уменьшает размер водяного знака.
           Переприменяет знак с новым размером.
           """
        if self.watermark_image is None or self.photo_image is None:
            print("Сначала загрузите фото и водяной знак")
            return

        # Уменьшаем размер
        self.watermark_scale = max(0.05, self.watermark_scale - 0.02)
        self.apply_watermark()


    def reset_watermark(self):
        """Сбрасывает положение водяного знака в правый нижний угол.
            Возвращает масштаб к 30%. Переприменяет знак.
            """
        if self.watermark_image is None or self.photo_image is None:
            print("Сначала загрузите фото и водяной знак")
            return

        # Сбрасываем позицию
        self.watermark_position = None

        # Сбрасываем масштаб к 30%
        self.watermark_scale = 0.3

        # Переприменяем водяной знак
        self.apply_watermark()
        print("Водяной знак сброшен в правый нижний угол (размер 30%)")

    def invert_watermark(self):
        """Инвертирует цвета водяного знака (чёрное ↔ белое).
            Сохраняет прозрачность. Переприменяет знак на фото.
            """
        if self.watermark_image is None:
            print("Сначала загрузите водяной знак")
            return

        # Инвертируем водяной знак (сохраняем прозрачность)
        r, g, b, a = self.watermark_image.split()
        r = r.point(lambda p: 255 - p)
        g = g.point(lambda p: 255 - p)
        b = b.point(lambda p: 255 - p)
        self.watermark_image = Image.merge("RGBA", (r, g, b, a))

        # Если фото уже загружено — переприменяем знак
        if self.photo_image is not None:
            self.apply_watermark()

        print("Водяной знак инвертирован")

    def save_image(self):
        """Сохраняет результат (фото с водяным знаком) в файл.
            Поддерживает форматы JPG, PNG, BMP.
            При сохранении в JPG конвертирует в RGB.
            """
        if self.result_image is None:
            print("Сначала загрузите фото и водяной знак")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[
                ("JPEG", "*.jpg"),
                ("PNG", "*.png"),
                ("BMP", "*.bmp")
            ],
            title="Сохранить изображение"
        )

        if not file_path:
            print("Сохранение отменено")
            return

        if file_path.lower().endswith(('.jpg', '.jpeg')):
            self.result_image.convert("RGB").save(file_path, quality=95)
        else:
            self.result_image.save(file_path)

        print(f"Сохранено: {file_path}")

    def on_photo_click(self, event):
        """Обрабатывает клик по фото.
            Вычисляет координаты клика и перемещает водяной знак так,
            чтобы его центр оказался в точке клика.
            """
        if self.watermark_image is None or self.photo_image is None:
            print("Сначала загрузите фото и водяной знак")
            return

        if self.display_width == 0 or self.display_height == 0:
            print("Изображение ещё не загружено")
            return

        x, y = event.x, event.y

        display_w, display_h = self.display_width, self.display_height
        img_w, img_h = self.photo_image.width, self.photo_image.height

        scale_x = img_w / display_w
        scale_y = img_h / display_h

        real_x = int(x * scale_x)
        real_y = int(y * scale_y)

        wm_w, wm_h = self.watermark_image.width, self.watermark_image.height
        pos_x = real_x - wm_w // 2
        pos_y = real_y - wm_h // 2

        self.watermark_position = (pos_x, pos_y)

        self.apply_watermark()
        print(f"Водяной знак перемещён в ({pos_x}, {pos_y})")


if __name__ == "__main__":
    root = tk.Tk()
    app = WatermarkApp(root)
    root.mainloop()