"""
╔══════════════════════════════════════════════════════════════════╗
║           ФИЛЬТР И КОНВЕРТЕР ДАТАСЕТА                           ║
║  Применяет те же фильтры что сборщик, копирует JPG,             ║
║  конвертирует WEBP → JPG, остальное пропускает.                 ║
╚══════════════════════════════════════════════════════════════════╝

Зависимости:
    pip install pillow tqdm imagehash
"""

# ╔══════════════════════════════════════════════════════════════════╗
# ║                        CONFIG                                   ║
# ╚══════════════════════════════════════════════════════════════════╝

src_folders = [
    "dataset_old/class_1_buildings",
    "dataset_old/class_2_food",
    "dataset_old/class_3_cars",
    "dataset_old/class_4_animals",
    "dataset_old/class_5_nature",
    "dataset_old/class_6_people",
    "dataset_old/class_7_interiors",
]

dst_folders = [
    "dataset_new/class_1_buildings",
    "dataset_new/class_2_food",
    "dataset_new/class_3_cars",
    "dataset_new/class_4_animals",
    "dataset_new/class_5_nature",
    "dataset_new/class_6_people",
    "dataset_new/class_7_interiors",
]

# --- Качество сохранения JPEG ---
JPEG_QUALITY          = 92

# --- Размер ---
MAX_IMAGE_SIDE        = 1920    # Максимальная сторона (пиксели), больше — ресайз
MIN_IMAGE_SIDE        = 500     # Минимальная сторона — меньше отбрасываем
MIN_FILE_SIZE_BYTES   = 20_000  # Минимальный размер файла (20 КБ)

# --- Фильтры содержимого ---
MONOTONE_BG_THRESHOLD = 0.55    # Доля монотонных пикселей => фон (0–1)
LOW_DETAIL_THRESHOLD  = 12.0    # Минимальное SD яркости => иначе рисунок/заливка
MIN_ASPECT_RATIO      = 0.5     # Минимальное соотношение сторон (ширина/высота)
MAX_ASPECT_RATIO      = 2.2     # Максимальное соотношение сторон

# --- Дедупликация ---
PHASH_HAMMING_THRESHOLD = 10    # Расстояние Хэмминга: < порога => дубликат (8–12)

# --- Параллельность ---
MAX_WORKERS           = 8

# ╔══════════════════════════════════════════════════════════════════╗
# ║                        КОД                                     ║
# ╚══════════════════════════════════════════════════════════════════╝

import statistics
import threading
from concurrent.futures import as_completed, ThreadPoolExecutor
from pathlib import Path

import imagehash
from PIL import Image
from tqdm import tqdm


# ──────────────────────── Утилиты ────────────────────────

class AtomicCounter:
    def __init__(self, start: int = 0):
        self._value = start
        self._lock  = threading.Lock()

    def get_next(self) -> int:
        with self._lock:
            v = self._value
            self._value += 1
            return v


def _px(img: Image.Image) -> list:
    fn = getattr(img, "get_flattened_data", None) or img.getdata
    return list(fn())


# ──────────────────────── Фильтры (те же что в сборщике) ────────────────

def is_monotone_background(img: Image.Image) -> bool:
    small  = img.resize((100, 100)).convert("RGB")
    pixels = _px(small)
    mono   = sum(
        1 for r, g, b in pixels
        if (r > 220 and g > 220 and b > 220) or (r < 30 and g < 30 and b < 30)
    )
    return mono / len(pixels) > MONOTONE_BG_THRESHOLD


def is_low_detail(img: Image.Image) -> bool:
    gray   = img.resize((64, 64)).convert("L")
    pixels = _px(gray)
    try:
        return statistics.stdev(pixels) < LOW_DETAIL_THRESHOLD
    except Exception:
        return True


def is_duplicate(new_hash: imagehash.ImageHash, existing_hashes: list) -> bool:
    return any((new_hash - eh) < PHASH_HAMMING_THRESHOLD for eh in existing_hashes)


# ──────────────────────── Обработка одного файла ────────────────────────

# Возможные причины пропуска — для итоговой статистики
SKIP_FORMAT    = "формат"
SKIP_CORRUPT   = "повреждён"
SKIP_SMALL     = "маленький"
SKIP_FILESIZE  = "файл < 20 КБ"
SKIP_ASPECT    = "соотношение сторон"
SKIP_MONOTONE  = "монотонный фон"
SKIP_DETAIL    = "мало деталей"
SKIP_DUPLICATE = "дубликат"


def process_file(
    src_path: Path,
    dst_dir: Path,
    counter: AtomicCounter,
    existing_hashes: list,
    hashes_lock: threading.Lock,
    file_lock: threading.Lock,
) -> tuple[bool, str]:
    """
    Читает файл, прогоняет через все фильтры, сохраняет если прошёл.
    Возвращает (успех, причина_пропуска).
    """
    suffix = src_path.suffix.lower()

    # ── 1. Формат ──────────────────────────────────────────────────
    if suffix not in (".jpg", ".jpeg", ".webp"):
        return False, SKIP_FORMAT

    # ── 2. Минимальный размер файла ────────────────────────────────
    try:
        file_size = src_path.stat().st_size
    except OSError:
        return False, SKIP_CORRUPT
    if file_size < MIN_FILE_SIZE_BYTES:
        return False, SKIP_FILESIZE

    # ── 3. Открываем и проверяем целостность ───────────────────────
    try:
        img = Image.open(src_path)
        img.verify()          # проверка структуры файла
        img = Image.open(src_path)   # повторно — verify() закрывает файл
    except Exception:
        return False, SKIP_CORRUPT

    # ── 4. Размер сторон ───────────────────────────────────────────
    if img.width < MIN_IMAGE_SIDE or img.height < MIN_IMAGE_SIDE:
        return False, SKIP_SMALL

    # ── 5. Соотношение сторон ──────────────────────────────────────
    aspect = img.width / img.height
    if not (MIN_ASPECT_RATIO <= aspect <= MAX_ASPECT_RATIO):
        return False, SKIP_ASPECT

    # ── 6. Конвертация в RGB (нужна для всех дальнейших проверок) ──
    if img.mode != "RGB":
        img = img.convert("RGB")

    # ── 7. Монотонный фон ──────────────────────────────────────────
    if is_monotone_background(img):
        return False, SKIP_MONOTONE

    # ── 8. Мало деталей (рисунок / заливка) ───────────────────────
    if is_low_detail(img):
        return False, SKIP_DETAIL

    # ── 9. Дедупликация pHash ──────────────────────────────────────
    h = imagehash.phash(img, hash_size=8)
    with hashes_lock:
        if is_duplicate(h, existing_hashes):
            return False, SKIP_DUPLICATE
        existing_hashes.append(h)

    # ── 10. Ресайз если нужно ──────────────────────────────────────
    if img.width > MAX_IMAGE_SIDE or img.height > MAX_IMAGE_SIDE:
        img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)

    # ── 11. Сохранение ─────────────────────────────────────────────
    idx      = counter.get_next()
    dst_path = dst_dir / f"{idx:05d}.jpg"

    try:
        with file_lock:
            # На случай редкого коллизионного совпадения индексов
            while dst_path.exists():
                idx      = counter.get_next()
                dst_path = dst_dir / f"{idx:05d}.jpg"
            img.save(dst_path, format="JPEG", quality=JPEG_QUALITY, optimize=True)
    except Exception as e:
        dst_path.unlink(missing_ok=True)
        return False, f"ошибка записи: {e}"

    return True, ""


# ──────────────────────── Обработка одной папки ────────────────────────

def process_folder(src: str, dst: str, pair_idx: int, total_pairs: int) -> dict:
    src_dir = Path(src)
    dst_dir = Path(dst)

    stats = {
        "total":     0,
        "saved":     0,
        SKIP_FORMAT:    0,
        SKIP_CORRUPT:   0,
        SKIP_FILESIZE:  0,
        SKIP_SMALL:     0,
        SKIP_ASPECT:    0,
        SKIP_MONOTONE:  0,
        SKIP_DETAIL:    0,
        SKIP_DUPLICATE: 0,
        "other_error":  0,
    }

    if not src_dir.exists():
        tqdm.write(f"  ❌ Папка не найдена: {src_dir}")
        return stats

    dst_dir.mkdir(parents=True, exist_ok=True)

    all_files = [p for p in src_dir.rglob("*") if p.is_file()]
    stats["total"] = len(all_files)

    if not all_files:
        tqdm.write(f"  ⚠️  Нет файлов в {src_dir}")
        return stats

    counter      = AtomicCounter(start=0)
    existing_hashes: list = []
    hashes_lock  = threading.Lock()
    file_lock    = threading.Lock()
    stats_lock   = threading.Lock()

    label = f"[{pair_idx}/{total_pairs}] {src_dir.name}"

    pbar = tqdm(
        total=len(all_files),
        desc=f"  {label}",
        unit="файл",
        colour="green",
        dynamic_ncols=True,
        position=1,
        leave=False,
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]",
    )

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(
                process_file,
                f, dst_dir, counter,
                existing_hashes, hashes_lock, file_lock,
            ): f
            for f in all_files
        }

        for future in as_completed(futures):
            ok, reason = future.result()

            with stats_lock:
                if ok:
                    stats["saved"] += 1
                elif reason in stats:
                    stats[reason] += 1
                else:
                    stats["other_error"] += 1

            pbar.set_postfix_str(
                f"✓{stats['saved']} dup{stats[SKIP_DUPLICATE]} "
                f"mono{stats[SKIP_MONOTONE]} det{stats[SKIP_DETAIL]}",
                refresh=False,
            )
            pbar.update(1)

    pbar.close()
    return stats


# ──────────────────────── MAIN ────────────────────────

if __name__ == "__main__":
    import time

    if len(src_folders) != len(dst_folders):
        raise ValueError(
            f"src_folders и dst_folders должны совпадать по длине "
            f"(src={len(src_folders)}, dst={len(dst_folders)})"
        )

    start       = time.perf_counter()
    total_pairs = len(src_folders)

    print("=" * 70)
    print("🔄  Фильтр и конвертер датасета")
    print(f"📂  Пар папок          : {total_pairs}")
    print(f"🧵  Потоков            : {MAX_WORKERS}")
    print(f"🎨  Качество JPEG      : {JPEG_QUALITY}")
    print(f"📐  Мин. сторона       : {MIN_IMAGE_SIDE} px")
    print(f"📐  Макс. сторона      : {MAX_IMAGE_SIDE} px")
    print(f"💾  Мин. файл          : {MIN_FILE_SIZE_BYTES // 1000} КБ")
    print(f"🔍  pHash порог        : {PHASH_HAMMING_THRESHOLD} бит")
    print(f"🎭  Монотонный фон     : > {MONOTONE_BG_THRESHOLD:.0%} пикселей")
    print(f"📊  Мин. детализация   : SD > {LOW_DETAIL_THRESHOLD}")
    print(f"📋  Форматы            : JPG / JPEG → копия  |  WEBP → JPEG  |  остальное пропуск")
    print("=" * 70)

    overall = tqdm(
        total=total_pairs,
        desc="Общий прогресс",
        unit="папка",
        colour="cyan",
        position=0,
        leave=True,
        dynamic_ncols=True,
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} папок [{elapsed}]",
    )

    grand = {
        "total": 0, "saved": 0,
        SKIP_FORMAT: 0, SKIP_CORRUPT: 0, SKIP_FILESIZE: 0,
        SKIP_SMALL: 0, SKIP_ASPECT: 0, SKIP_MONOTONE: 0,
        SKIP_DETAIL: 0, SKIP_DUPLICATE: 0, "other_error": 0,
    }

    for i, (src, dst) in enumerate(zip(src_folders, dst_folders), 1):
        tqdm.write(f"\n{'─' * 70}")
        tqdm.write(f"  [{i}/{total_pairs}]  {src}")
        tqdm.write(f"           →  {dst}")
        tqdm.write(f"{'─' * 70}")

        try:
            res = process_folder(src, dst, i, total_pairs)
        except Exception as e:
            tqdm.write(f"  ❌ Критическая ошибка: {e}")
            overall.update(1)
            continue

        for k in grand:
            grand[k] += res.get(k, 0)

        skipped = res["total"] - res["saved"]
        tqdm.write(
            f"  ✅ сохранено: {res['saved']} / {res['total']}  "
            f"(отброшено: {skipped})\n"
            f"     формат:{res[SKIP_FORMAT]}  "
            f"повреждён:{res[SKIP_CORRUPT]}  "
            f"размер файла:{res[SKIP_FILESIZE]}  "
            f"маленький:{res[SKIP_SMALL]}\n"
            f"     соотношение:{res[SKIP_ASPECT]}  "
            f"монотонный:{res[SKIP_MONOTONE]}  "
            f"детали:{res[SKIP_DETAIL]}  "
            f"дубликат:{res[SKIP_DUPLICATE]}"
        )

        overall.update(1)

    overall.close()

    elapsed = time.perf_counter() - start
    h, rem  = divmod(int(elapsed), 3600)
    m, s    = divmod(rem, 60)

    grand_skipped = grand["total"] - grand["saved"]

    print("\n" + "=" * 70)
    print("🎉  ВСЁ ЗАВЕРШЕНО!")
    print(f"📁  Обработано файлов  : {grand['total']}")
    print(f"✅  Сохранено          : {grand['saved']}")
    print(f"⏭️   Отброшено всего    : {grand_skipped}")
    print(f"   ├ формат            : {grand[SKIP_FORMAT]}")
    print(f"   ├ повреждён         : {grand[SKIP_CORRUPT]}")
    print(f"   ├ файл < 20 КБ      : {grand[SKIP_FILESIZE]}")
    print(f"   ├ маленький         : {grand[SKIP_SMALL]}")
    print(f"   ├ соотношение сторон: {grand[SKIP_ASPECT]}")
    print(f"   ├ монотонный фон    : {grand[SKIP_MONOTONE]}")
    print(f"   ├ мало деталей      : {grand[SKIP_DETAIL]}")
    print(f"   └ дубликат (pHash)  : {grand[SKIP_DUPLICATE]}")
    print(f"⏱️   Время              : {h} ч {m} мин {s} сек")
    print("=" * 70)