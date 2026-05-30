from PIL import Image
import tkinter as tk
from tkinter import filedialog
import os


def upscale_image():
    # Скрываем главное окно tkinter
    root = tk.Tk()
    root.withdraw()

    # ==================== ВЫБОР ФАЙЛА ====================
    print("Открывается окно выбора файла...")

    input_path = filedialog.askopenfilename(
        title="Выберите изображение для увеличения в 4 раза",
        filetypes=[
            ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.webp"),
            ("All files", "*.*")
        ]
    )

    if not input_path:
        print(" Файл не выбран.")
        return

    try:
        # Открываем изображение
        img = Image.open(input_path)
        print(f"Открыто: {img.width}×{img.height} — {os.path.basename(input_path)}")

        # Увеличиваем в 4 раза
        new_width = img.width * 4
        new_height = img.height * 4

        print("Увеличиваем изображение в 4 раза (высокое качество)...")
        upscaled = img.resize((new_width, new_height), Image.LANCZOS)

        # ==================== СОХРАНЕНИЕ ФАЙЛА ====================
        default_name = os.path.splitext(input_path)[0] + "_4x"
        default_ext = os.path.splitext(input_path)[1]

        output_path = filedialog.asksaveasfilename(
            title="Сохранить увеличенное изображение как...",
            initialfile=os.path.basename(default_name),
            defaultextension=default_ext,
            filetypes=[
                ("JPEG", "*.jpg *.jpeg"),
                ("PNG", "*.png"),
                ("BMP", "*.bmp"),
                ("All files", "*.*")
            ]
        )

        if not output_path:
            print(" Сохранение отменено.")
            return

        # Сохраняем
        upscaled.save(output_path)

        print("\n УСПЕШНО!")
        print(f"   Оригинал:  {img.width}×{img.height}")
        print(f"   Новое:     {new_width}×{new_height}")
        print(f"   Сохранено: {output_path}")

    except Exception as e:
        print(f" Ошибка: {e}")


# ============================
if __name__ == "__main__":
    print("=== Увеличение изображения в 4 раза ===\n")

    # Запускаем с графическим интерфейсом
    upscale_image()

    input("\nНажмите Enter для выхода...")