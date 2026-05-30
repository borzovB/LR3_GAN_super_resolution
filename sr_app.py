# Super-Resolution x4 Studio - v14.1 (FIXED + DIFF MAP)
# Встроено: автоматическое сравнение SR vs Bicubic, метрики PSNR/SSIM/Edge, карта различий

import os
import sys
import threading
import queue
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image, ImageTk
import customtkinter as ctk

# ============================================================================
# КОНФИГУРАЦИЯ
# ============================================================================
PATCH_SIZE = 64
OVERLAP = 16
SCALE_FACTOR = 4
RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)

# ──────────────────────────────────────────────────────────────
# 📊 ЧЕСТНЫЕ МЕТРИКИ + КАРТА РАЗЛИЧИЙ
# ─────────────────────────────────────────────────────────────
import cv2


def calc_psnr(img1, img2):
    a1 = np.array(img1, dtype=np.float32) / 255.0
    a2 = np.array(img2, dtype=np.float32) / 255.0
    mse = np.mean((a1 - a2) ** 2)
    return float('inf') if mse == 0 else 20 * np.log10(1.0 / np.sqrt(mse))


def calc_ssim(img1, img2):
    a1 = tf.convert_to_tensor(np.array(img1, dtype=np.float32) / 255.0)
    a2 = tf.convert_to_tensor(np.array(img2, dtype=np.float32) / 255.0)
    return float(tf.image.ssim(a1, a2, max_val=1.0).numpy())


def calc_edge_contrast(img):
    """Контраст краёв (Sobel). Устойчив к шуму."""
    gray = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    sx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    sy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.sqrt(sx ** 2 + sy ** 2)
    return float(np.mean(mag))


def generate_difference_map(bicubic, sr, save_path=None):
    """Создаёт карту различий."""
    b = np.array(bicubic, dtype=np.float32)
    s = np.array(sr, dtype=np.float32)
    diff = np.abs(b - s)
    diff = (diff / diff.max() * 255).astype(np.uint8)
    diff_img = Image.fromarray(diff)
    if save_path:
        diff_img.save(save_path)
        # Также сохраняем усиленную версию для наглядности
        enhanced = Image.fromarray(np.clip(diff * 3, 0, 255).astype(np.uint8))
        enhanced.save(save_path.replace('.png', '_enhanced.png'))
    return diff_img


def analyze_quality(bicubic_img, sr_img, save_dir=None):
    if bicubic_img.size != sr_img.size:
        bicubic_img = bicubic_img.resize(sr_img.size, Image.Resampling.BICUBIC)

    psnr = calc_psnr(bicubic_img, sr_img)
    ssim = calc_ssim(bicubic_img, sr_img)
    edge_bic = calc_edge_contrast(bicubic_img)
    edge_sr = calc_edge_contrast(sr_img)
    edge_gain = ((edge_sr - edge_bic) / max(edge_bic, 1e-6)) * 100

    diff_path = None
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
        timestamp = f"{int(Path(bicubic_img.filename).stem) if hasattr(bicubic_img, 'filename') else 'output'}"
        diff_path = os.path.join(save_dir, f"diff_{timestamp}.png")
        generate_difference_map(bicubic_img, sr_img, diff_path)

    # Честный вердикт
    if psnr > 28.0 and edge_gain < 15.0:
        verdict = "⚠️ МОДЕЛЬ ПОВТОРЯЕТ БИКУБИК: высокий PSNR, но нет новой детализации."
    elif edge_gain > 20.0 and ssim < 0.75:
        verdict = "🔊 МОДЕЛЬ ДОБАВЛЯЕТ ШУМ: края резче, но структура нарушена."
    elif edge_gain > 10.0 and ssim > 0.75:
        verdict = "✅ МОДЕЛЬ УЛУЧШАЕТ: виден прирост реальных текстур."
    else:
        verdict = "⚖️ НЕЙТРАЛЬНО: изменения минимальны."

    report = (
        f"📊 СРАВНЕНИЕ КАЧЕСТВА\n"
        f"   • PSNR (SR vs Bicubic): {psnr:.2f} dB {'(⚠️ подозрительно высоко)' if psnr > 28 else ''}\n"
        f"   • SSIM (структура)    : {ssim:.4f}\n"
        f"   • Контраст краёв Bic  : {edge_bic:.3f}\n"
        f"   • Контраст краёв SR   : {edge_sr:.3f} ({edge_gain:+.1f}%)\n"
        f"   • {verdict}\n"
        f"   💡 Карта различий: {diff_path if diff_path else 'не сохранена'}"
    )
    return report, psnr, ssim, edge_gain, diff_path


# ============================================================================
#  УТИЛИТЫ ПАТЧЕЙ
# ============================================================================
def preprocess_patch(patch: Image.Image, size=PATCH_SIZE) -> np.ndarray:
    arr = np.array(patch.resize((size, size), Image.Resampling.BICUBIC)).astype(np.float32)
    return np.expand_dims(arr / 127.5 - 1.0, axis=0)


def postprocess_patch(tensor: np.ndarray) -> Image.Image:
    arr = np.clip((tensor[0] + 1.0) * 127.5, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def extract_patches(img: Image.Image, patch_size=PATCH_SIZE, overlap=OVERLAP):
    orig_w, orig_h = img.size
    if orig_w < patch_size or orig_h < patch_size:
        pad_w, pad_h = max(0, patch_size - orig_w), max(0, patch_size - orig_h)
        arr = np.pad(np.array(img), ((0, pad_h), (0, pad_w), (0, 0)), mode='edge')
        img = Image.fromarray(arr)

    patches = []
    step = patch_size - overlap
    w, h = img.size
    for y in range(0, h - patch_size + 1, step):
        for x in range(0, w - patch_size + 1, step):
            patches.append((img.crop((x, y, x + patch_size, y + patch_size)), x, y))
    return patches, orig_w, orig_h


def merge_patches(patches, orig_w, orig_h, patch_size=PATCH_SIZE, overlap=OVERLAP, scale=SCALE_FACTOR):
    tw, th = orig_w * scale, orig_h * scale
    res = np.zeros((th, tw, 3), dtype=np.float32)
    wgt = np.zeros((th, tw), dtype=np.float32)
    s_ov = overlap * scale

    for p_img, x, y in patches:
        arr = np.array(p_img).astype(np.float32)
        ph, pw = arr.shape[:2]
        mask = np.ones((ph, pw), dtype=np.float32)
        if s_ov > 0:
            for i in range(s_ov):
                if i < pw:
                    v = (i + 1) / (s_ov + 1)
                    if x > 0: mask[:, i] *= v
                    if x + patch_size < orig_w: mask[:, -(i + 1)] *= v
            for i in range(s_ov):
                if i < ph:
                    v = (i + 1) / (s_ov + 1)
                    if y > 0: mask[i, :] *= v
                    if y + patch_size < orig_h: mask[-(i + 1), :] *= v

        ty, tx = y * scale, x * scale
        res[ty:ty + ph, tx:tx + pw] += arr * mask[..., None]
        wgt[ty:ty + ph, tx:tx + pw] += mask

    wgt = np.maximum(wgt[..., None], 1e-6)
    return Image.fromarray((res / wgt).astype(np.uint8)[:th, :tw])


# ============================================================================
#  РАБОЧИЙ ПОТОК
# ============================================================================
class SingleWorker(threading.Thread):
    def __init__(self, model, img_path, callback, patch_size=PATCH_SIZE, overlap=OVERLAP, scale=SCALE_FACTOR):
        super().__init__(daemon=True)
        self.model = model
        self.img_path = img_path
        self.callback = callback
        self.ps = patch_size
        self.ov = overlap
        self.sc = scale

    def run(self):
        try:
            self.callback("progress", 10, "Загрузка изображения...")
            img = Image.open(self.img_path).convert("RGB")
            orig_size = img.size

            self.callback("progress", 25, "Генерация Bicubic (базовый вариант)...")
            bicubic = img.resize((orig_size[0] * self.sc, orig_size[1] * self.sc), Image.Resampling.BICUBIC)

            self.callback("progress", 35, "Разбиение на патчи...")
            patches, ow, oh = extract_patches(img, self.ps, self.ov)
            total = len(patches)

            self.callback("progress", 45, f"Инференс модели ({total} патчей)...")
            enhanced = []
            for i, (patch, x, y) in enumerate(patches):
                prog = 45 + int(40 * (i + 1) / total)
                self.callback("progress", prog, f"Патч {i + 1}/{total}")
                sr = self.model.predict(preprocess_patch(patch, self.ps), verbose=0)
                enhanced.append((postprocess_patch(sr), x, y))

            self.callback("progress", 85, "Сборка результата SR...")
            sr_img = merge_patches(enhanced, ow, oh, self.ps, self.ov, self.sc)

            self.callback("progress", 90, "Анализ качества...")
            report, psnr, ssim, gain, diff_path = analyze_quality(bicubic, sr_img, save_dir=RESULTS_DIR)

            print("\n" + "=" * 50)
            print(report)
            print("=" * 50 + "\n")

            self.callback("metrics", report, psnr, ssim, gain, diff_path)
            self.callback("progress", 100, f"Готово! {orig_size} → {sr_img.size}")
            self.callback("done", True, {"image": sr_img, "size": sr_img.size, "orig": orig_size, "diff": diff_path})

        except Exception as e:
            import traceback
            self.callback("done", False, {"error": f"{str(e)}\n{traceback.format_exc()}"})


# ============================================================================
# 🖥️ ГЛАВНОЕ ОКНО
# ============================================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.model = None
        self.current_img_path = None
        self.result_img = None
        self.diff_path = None
        self._preview_refs = {}
        self._q = queue.Queue()
        self._poll_queue()

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        self.title("Super-Resolution x4 Studio")
        self.geometry("1250x850")
        self.minsize(1000, 700)
        self._build_ui()

    def _poll_queue(self):
        try:
            while True:
                action, *args = self._q.get_nowait()
                if action == "progress":
                    self.progress.set(args[0] / 100)
                    self.status_lbl.configure(text=args[1])
                elif action == "metrics":
                    report, psnr, ssim, gain, diff_path = args
                    self.log_box.insert(tk.END, report + "\n\n")
                    self.log_box.see(tk.END)
                    if diff_path:
                        self.diff_path = diff_path
                        self.btn_view_diff.configure(state="normal")
                elif action == "done":
                    ok, data = args
                    self.progress.set(1)
                    if ok:
                        self.result_img = data["image"]
                        self.res_frame.pack(side="left", fill="both", expand=True, padx=5)
                        self._show_preview(self.res_label, self.result_img, "res")
                        self.btn_save.configure(state="normal")
                        self.status_lbl.configure(text=f"Готово: {data['orig']} → {data['size']}", text_color="#4CAF50")
                    else:
                        self.status_lbl.configure(text="Ошибка", text_color="#F44336")
                        messagebox.showerror("Ошибка", data.get("error", "Неизвестная ошибка"))
                    self.btn_run.configure(state="normal")
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    def _build_ui(self):
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=15, pady=15)
        tab = self.tabs.add("Одно изображение")

        # Левая панель
        left = ctk.CTkFrame(tab, width=320)
        left.pack(side="left", fill="both", padx=(15, 5), pady=15)
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="🤖 Модель", font=("Segoe UI", 14, "bold")).pack(pady=(10, 5))
        ctk.CTkButton(left, text="Выбрать модель (Generator)", command=self.load_model, height=40,
                      fg_color="#FF9800").pack(pady=8, padx=10, fill="x")
        self.model_status = ctk.CTkLabel(left, text="Модель не загружена", text_color="#F44336")
        self.model_status.pack(pady=5)

        ctk.CTkLabel(left, text="🖼️ Изображение", font=("Segoe UI", 14, "bold")).pack(pady=(15, 5))
        ctk.CTkButton(left, text="Выбрать файл", command=self.pick_single, height=40).pack(pady=8, padx=10, fill="x")
        self.btn_run = ctk.CTkButton(left, text="🚀 Увеличить x4", command=self.run_single, state="disabled", height=50,
                                     fg_color="#4CAF50")
        self.btn_run.pack(pady=15, padx=10, fill="x")

        self.progress = ctk.CTkProgressBar(left)
        self.progress.pack(fill="x", padx=10, pady=5)
        self.status_lbl = ctk.CTkLabel(left, text="Выберите модель", text_color="#FF9800")
        self.status_lbl.pack(pady=5)

        # Правая часть
        right = ctk.CTkFrame(tab)
        right.pack(side="right", fill="both", expand=True, padx=5, pady=15)

        self.welcome = ctk.CTkFrame(right, fg_color="transparent")
        ctk.CTkLabel(self.welcome, text="Загрузите модель и изображение", font=("Segoe UI", 16),
                     text_color="#888").pack(expand=True)
        self.welcome.pack(fill="both", expand=True)

        self.img_frame = ctk.CTkFrame(right)
        ctk.CTkLabel(self.img_frame, text="Исходное", font=("Segoe UI", 12, "bold")).pack(pady=(5, 5))
        self.img_label = tk.Label(self.img_frame, bg="#1a1a1a")
        self.img_label.pack(fill="both", expand=True, padx=5, pady=5)

        self.res_frame = ctk.CTkFrame(right)
        ctk.CTkLabel(self.res_frame, text="Результат (x4)", font=("Segoe UI", 12, "bold")).pack(pady=(5, 5))
        self.res_label = tk.Label(self.res_frame, bg="#1a1a1a")
        self.res_label.pack(fill="both", expand=True, padx=5, pady=5)

        # Журнал анализа
        log_frame = ctk.CTkFrame(right, height=200)
        log_frame.pack(fill="x", padx=5, pady=(5, 10))
        ctk.CTkLabel(log_frame, text="📊 Журнал анализа качества", font=("Segoe UI", 12, "bold")).pack(anchor="w",
                                                                                                      padx=10,
                                                                                                      pady=(5, 0))
        self.log_box = tk.Text(log_frame, bg="#111", fg="#ddd", font=("Consolas", 10), wrap=tk.WORD, height=7)
        self.log_box.pack(fill="both", expand=True, padx=10, pady=5)

        # Кнопки
        btns = ctk.CTkFrame(right, fg_color="transparent")
        btns.pack(fill="x", padx=10, pady=(0, 10))
        self.btn_save = ctk.CTkButton(btns, text="💾 Сохранить SR", command=self.save_result, state="disabled",
                                      fg_color="#2196F3")
        self.btn_save.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.btn_view_diff = ctk.CTkButton(btns, text="👁️ Карта различий", command=self.view_difference,
                                           state="disabled", fg_color="#9C27B0")
        self.btn_view_diff.pack(side="left", fill="x", expand=True, padx=(0, 5))

        ctk.CTkButton(btns, text="🗑️ Очистить", command=self.clear_all, fg_color="#F44336").pack(side="left", fill="x",
                                                                                                 expand=True)

    def load_model(self):
        path = filedialog.askopenfilename(title="Выберите модель",
                                          filetypes=[("HDF5", "*.h5"), ("Keras", "*.keras"), ("All", "*.*")])
        if not path: return
        try:
            self.status_lbl.configure(text="Загрузка...", text_color="#FF9800")
            self.update()
            m = tf.keras.models.load_model(path, compile=False)
            m.trainable = False
            if not (m.input_shape[1:3] == (64, 64) and m.output_shape[1:3] == (256, 256)):
                raise ValueError(
                    f"Неверная архитектура.\nОжидается: 64×64 → 256×256\nПолучено: {m.input_shape[1:3]} → {m.output_shape[1:3]}")
            self.model = m
            self.model_status.configure(text="✓ Модель загружена", text_color="#4CAF50")
            self.btn_run.configure(state="normal")
            self.status_lbl.configure(text="Модель готова", text_color="#4CAF50")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def pick_single(self):
        if not self.model: messagebox.showwarning("Внимание", "Сначала выберите модель!"); return
        p = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.webp")])
        if p: self.load_image(p)

    def load_image(self, path):
        self.current_img_path = path
        try:
            img = Image.open(path)
            self.welcome.pack_forget()
            self.img_frame.pack(side="left", fill="both", expand=True, padx=5)
            self._show_preview(self.img_label, img, "src")
            self.status_lbl.configure(text=f"Загружено: {Path(path).name}", text_color="#4CAF50")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _show_preview(self, lbl, img, key):
        cp = img.copy()
        cp.thumbnail((500, 500), Image.Resampling.LANCZOS)
        ph = ImageTk.PhotoImage(cp)
        self._preview_refs[key] = ph
        lbl.configure(image=ph, text="", width=cp.width, height=cp.height)

    def clear_all(self):
        self.current_img_path = self.result_img = self.diff_path = None
        self.img_frame.pack_forget()
        self.res_frame.pack_forget()
        self.welcome.pack(fill="both", expand=True)
        self.btn_run.configure(state="normal" if self.model else "disabled")
        self.btn_save.configure(state="disabled")
        self.btn_view_diff.configure(state="disabled")
        self.log_box.delete(1.0, tk.END)
        self.status_lbl.configure(text="Готов" if self.model else "Выберите модель",
                                  text_color="#4CAF50" if self.model else "#FF9800")
        self.progress.set(0)
        self._preview_refs.clear()

    def run_single(self):
        if not self.model or not self.current_img_path: return
        self.btn_run.configure(state="disabled")
        self.progress.set(0)
        self.status_lbl.configure(text="Обработка...", text_color="#FF9800")
        self.log_box.insert(tk.END, "⏳ Запуск анализа...\n")
        self.log_box.see(tk.END)

        def cb(act, *args): self._q.put((act, *args))

        SingleWorker(self.model, self.current_img_path, cb).start()

    def save_result(self):
        if not self.result_img: return
        p = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if p:
            try:
                self.result_img.save(p, "PNG" if p.endswith(".png") else "JPEG", quality=95)
                messagebox.showinfo("Успех", f"Сохранено:\n{p}")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def view_difference(self):
        if self.diff_path and os.path.exists(self.diff_path):
            try:
                diff_img = Image.open(self.diff_path)
                diff_window = ctk.CTkToplevel(self)
                diff_window.title("Карта различий (белое = изменения)")
                diff_window.geometry("600x600")

                lbl = tk.Label(diff_window)
                lbl.pack(fill="both", expand=True, padx=10, pady=10)

                cp = diff_img.copy()
                cp.thumbnail((550, 550), Image.Resampling.LANCZOS)
                ph = ImageTk.PhotoImage(cp)
                lbl.configure(image=ph, text="")
                diff_window.photo = ph

                ctk.CTkLabel(diff_window,
                             text="💡 Белые области = где модель внесла изменения\nЧем ярче, тем сильнее отличие от Bicubic",
                             font=("Segoe UI", 11), text_color="#888").pack(pady=(0, 10))
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось открыть карту различий:\n{str(e)}")
        else:
            messagebox.showinfo("Информация", "Карта различий ещё не сгенерирована.\nЗапустите обработку изображения.")


if __name__ == "__main__":
    app = App()
    app.mainloop()