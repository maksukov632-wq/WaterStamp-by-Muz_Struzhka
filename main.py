import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageOps


class WatermarkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WaterStamp")
        self.root.geometry("900x700")

        # Переменные для изображений
        self.photo_image = None
        self.photo_tk = None

        # Кнопка загрузки фото
        self.btn_open_photo = tk.Button(root, text="📷 Открыть фото", command=self.open_photo)
        self.btn_open_photo.pack(pady=10)

        # Метка для отображения фото
        self.label_photo = tk.Label(root)
        self.label_photo.pack(pady=10)

        # Кнопки (заглушки)
        self.btn_open_watermark = tk.Button(root, text="🖼️ Открыть водяной знак", command=self.open_watermark)
        self.btn_open_watermark.pack(pady=5)

        self.btn_save = tk.Button(root, text="💾 Сохранить", command=self.save_image)
        self.btn_save.pack(pady=5)

    def open_photo(self):
        # Диалог выбора файла
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[("Изображения", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )

        if not file_path:
            return  # пользователь отменил

        # Загружаем изображение
        self.photo_image = Image.open(file_path)
        self.photo_image = fix_orientation(self.photo_image)


        # Показываем его
        self.show_image(self.photo_image)

    from PIL import Image, ImageTk, ImageOps

    def fix_orientation(img):
        """Поворачивает изображение согласно EXIF-данным"""
        try:
            exif = img._getexif()
            if exif:
                orientation = exif.get(0x0112)  # тег Orientation
                if orientation == 3:
                    img = img.rotate(180, expand=True)
                elif orientation == 6:
                    img = img.rotate(270, expand=True)
                elif orientation == 8:
                    img = img.rotate(90, expand=True)
        except (AttributeError, KeyError, IndexError, TypeError):
            # Если нет EXIF или ошибка — просто пропускаем
            pass
        return img

    def show_image(self, img):
        """Отображает изображение на Label (с масштабированием)"""
        # Масштабируем до 600x500 (сохраняем пропорции)
        img_copy = img.copy()
        img_copy.thumbnail((600, 500))

        # Конвертируем для Tkinter
        self.photo_tk = ImageTk.PhotoImage(img_copy)

        # Обновляем метку
        self.label_photo.config(image=self.photo_tk)
        self.label_photo.image = self.photo_tk

    def open_watermark(self):
        # Заглушка
        print("🖼️ Здесь будет выбор водяного знака")

    def save_image(self):
        # Заглушка
        print("💾 Здесь будет сохранение")




if __name__ == "__main__":
    root = tk.Tk()
    app = WatermarkApp(root)
    root.mainloop()