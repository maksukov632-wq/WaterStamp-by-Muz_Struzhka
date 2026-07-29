import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageOps


class WatermarkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WaterStamp")
        self.root.geometry("1024x800")

        # Переменные для изображений
        self.photo_image = None
        self.photo_tk = None
        self.watermark_image = None
        self.opacity = 100

        # Кнопка загрузки фото
        self.btn_open_photo = tk.Button(root, text="📷 Открыть фото", command=self.open_photo)
        self.btn_open_photo.pack(pady=10)

        # Метка для отображения фото
        self.label_photo = tk.Label(root)
        self.label_photo.pack(pady=10)

        # Кнопки (заглушки)
        self.btn_open_watermark = tk.Button(root, text="🖼️ Открыть водяной знак", command=self.open_watermark)
        self.btn_open_watermark.pack(pady=5)

        self.btn_apply = tk.Button(root, text="✏️ Применить водяной знак", command=self.apply_watermark)
        self.btn_apply.pack(pady=5)

        self.btn_save = tk.Button(root, text="💾 Сохранить", command=self.save_image)
        self.btn_save.pack(pady=5)

        # Ползунок прозрачности
        self.opacity_scale = tk.Scale(
            root,
            from_=10, to=100,
            orient=tk.HORIZONTAL,
            label="Прозрачность: %",
            command=self.update_opacity_label
        )
        self.opacity_scale.set(100)
        self.opacity_scale.pack(pady=5)

        # Метка для отображения текущей прозрачности
        self.opacity_label = tk.Label(root, text="Прозрачность: 100%")
        self.opacity_label.pack(pady=2)

        # Метка для водяного знака (отдельно от фото)
        self.label_watermark = tk.Label(root, text="Водяной знак:")
        self.label_watermark.pack(pady=5)

        self.label_watermark_img = tk.Label(root)
        self.label_watermark_img.pack(pady=5)


    def open_photo(self):
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[("Изображения", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )

        if not file_path:
            return

        self.photo_image = Image.open(file_path)
        self.photo_image = self.fix_orientation(self.photo_image)   # <-- исправлено
        self.show_image(self.photo_image)


    def fix_orientation(self, img):
        """Поворачивает изображение согласно EXIF-данным"""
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
        img_copy = img.copy()
        img_copy.thumbnail((600, 500))
        self.photo_tk = ImageTk.PhotoImage(img_copy)
        self.label_photo.config(image=self.photo_tk)
        self.label_photo.image = self.photo_tk

    def open_watermark(self):
        file_path = filedialog.askopenfilename(
            title="Выберите водяной знак (PNG с прозрачностью)",
            filetypes=[("PNG изображения", "*.png")]
        )

        if not file_path:
            return

        self.watermark_image = Image.open(file_path).convert("RGBA")

        # Показываем уменьшенную копию
        preview = self.watermark_image.copy()
        preview.thumbnail((200, 200))
        self.watermark_tk = ImageTk.PhotoImage(preview)
        self.label_watermark_img.config(image=self.watermark_tk)
        self.label_watermark_img.image = self.watermark_tk

        print("Водяной знак загружен")

    def update_opacity_label(self, value):
        self.opacity = int(value)
        self.opacity_label.config(text=f"Прозрачность: {self.opacity}%")

    def apply_watermark(self):
        if self.photo_image is None or self.watermark_image is None:
            print("⚠️ Сначала загрузите фото и водяной знак")
            return

        result = self.photo_image.copy().convert("RGBA")

        # Масштабируем
        new_width = int(result.width * 0.3)
        new_height = int(self.watermark_image.height * (new_width / self.watermark_image.width))
        watermark_resized = self.watermark_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Прозрачность (от 10% до 100%)
        opacity_factor = self.opacity / 100.0

        # Изменяем прозрачность водяного знака
        r, g, b, a = watermark_resized.split()
        a = a.point(lambda p: int(p * opacity_factor))
        watermark_resized = Image.merge("RGBA", (r, g, b, a))

        # Позиция (правый нижний угол)
        x = result.width - watermark_resized.width - 20
        y = result.height - watermark_resized.height - 20

        result.paste(watermark_resized, (x, y), watermark_resized)

        self.show_image(result)
        self.result_image = result
        print("Водяной знак наложен")

    def save_image(self):
        # Проверяем, есть ли что сохранять
        if not hasattr(self, 'result_image'):
            print("⚠️ Сначала примените водяной знак")
            return

        # Открываем диалог сохранения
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

        # Сохраняем результат
        # Если сохраняем в JPG — конвертируем в RGB (PNG с прозрачностью не поддерживается)
        if file_path.lower().endswith(('.jpg', '.jpeg')):
            self.result_image.convert("RGB").save(file_path, quality=95)
        else:
            self.result_image.save(file_path)

        print(f"Сохранено: {file_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = WatermarkApp(root)
    root.mainloop()
