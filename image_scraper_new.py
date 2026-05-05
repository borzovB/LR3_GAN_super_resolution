"""
╔══════════════════════════════════════════════════════════════════╗
║           СБОРЩИК ДАТАСЕТА РЕАЛЬНЫХ ФОТОГРАФИЙ                  ║
║  Все настройки — в блоке CONFIG ниже. Остальное не трогать.     ║
╚══════════════════════════════════════════════════════════════════╝

Зависимости:
    pip install pillow requests ddgs tqdm
"""

# ╔══════════════════════════════════════════════════════════════════╗
# ║                        CONFIG                                   ║
# ╚══════════════════════════════════════════════════════════════════╝

# --- Количество изображений ---
TARGET_PER_CLASS      = 200    # Сколько фото нужно на каждый класс

# --- Качество и размер ---
JPEG_QUALITY          = 92      # Качество сохранения JPEG (1–95)
MAX_IMAGE_SIDE        = 1920    # Максимальная сторона при сохранении (пиксели)
MIN_IMAGE_SIDE        = 500     # Минимальная сторона — меньше отбрасываем
MIN_FILE_SIZE_BYTES   = 20_000  # Минимальный размер файла (20 КБ)

# --- Фильтры содержимого ---
MONOTONE_BG_THRESHOLD = 0.55    # Доля монотонных пикселей => фон (0–1)
LOW_DETAIL_THRESHOLD  = 12.0    # Минимальное SD яркости => иначе рисунок
MIN_ASPECT_RATIO      = 0.5     # Минимальное соотношение сторон (ширина/высота)
MAX_ASPECT_RATIO      = 2.2     # Максимальное соотношение сторон

# --- Дедупликация ---
HASH_HAMMING_THRESHOLD = 10     # Расстояние Хэмминга: < порога => дубликат
HASH_HISTORY_LIMIT     = 200    # Сколько хешей загружать из уже скачанных файлов

# --- Сетевые параметры ---
REQUEST_TIMEOUT        = 3     # Таймаут скачивания одного изображения (сек)
MAX_WORKERS            = 12      # Потоков для параллельной загрузки
PAUSE_BETWEEN_QUERIES  = (1.0, 2.5)  # Случайная пауза между запросами (мин, макс сек)
DDGS_REGIONS           = ["ru-ru", "us-en", "wt-wt"]  # Ротация регионов поиска

# --- Классы и поисковые запросы ---
CLASSES = [
    {
        "folder": "dataset/class_1_buildings",
        "queries": [
            "многоэтажные хрущёвки двор фото",
            "панельные дома спальный район фото",
            "деревянный дом деревня фото",
            "частный дом дача огород фото",
            "небоскрёбы современный город фото",
            "офисное здание стеклянный фасад фото",
            "исторические здания старый город фото",
            "гараж гаражный кооператив фото",
            "промышленный завод цех снаружи фото",
            "жилой квартал застройка вид улица фото",
        ],
    },
    {
        "folder": "dataset/class_2_food",
        "queries": [
            "завтрак тарелка еда фото крупный план",
            "обед суп горячее блюдо тарелка фото",
            "ужин мясо гарнир тарелка стол фото",
            "праздничный стол салаты закуски фото",
            "шведский стол ресторан блюда фото",
            "пицца бургер фастфуд крупный план фото",
            "суши роллы японская еда фото",
            "блины пироги выпечка домашняя еда фото",
            "стейк мясо гриль ресторан фото",
            "салат свежие овощи тарелка фото",
        ],
    },
    {
        "folder": "dataset/class_3_cars",
        "queries": [
            "автомобиль Toyota улица парковка фото",
            "автомобиль BMW Mercedes дорога фото",
            "советский автомобиль Жигули Волга фото",
            "грузовик КамАЗ дорога фото",
            "маршрутка автобус городской транспорт фото",
            "спорткар Ferrari Lamborghini трек фото",
            "внедорожник SUV бездорожье природа фото",
            "такси город движение улица фото",
            "автомобиль на парковке торговый центр фото",
            "старый ретро автомобиль выставка фото",
        ],
    },
    {
        "folder": "dataset/class_4_animals",
        "queries": [
            "кошка дома на диване фото",
            "собака порода прогулка улица фото",
            "корова пастбище ферма фото",
            "лошадь поле природа фото",
            "дикий медведь лес природа фото",
            "лиса природа лес фото",
            "птицы воробей голубь город фото",
            "рыба аквариум фото",
            "свинья ферма животные фото",
            "кролик домашнее животное фото",
        ],
    },
    {
        "folder": "dataset/class_5_nature",
        "queries": [
            "лес деревья лето Россия фото",
            "поле пшеница закат фото",
            "горы пейзаж природа фото",
            "река озеро отражение природа фото",
            "зима снег лес деревья фото",
            "осенний парк листья фото",
            "морской берег волны фото",
            "луг цветы весна фото",
            "болото туман природа фото",
            "рассвет закат небо облака фото",
        ],
    },
    {
        "folder": "dataset/class_6_people",
        "queries": [
            "человек улица полный рост фото",
            "пожилой мужчина портрет естественный свет фото",
            "женщина портрет улица фото",
            "дети игровая площадка улица фото",
            "рабочий строитель завод фото",
            "врач больница работа фото",
            "продавец магазин прилавок фото",
            "семья прогулка парк фото",
            "молодёжь компания улица фото",
            "спортсмен тренировка стадион фото",
        ],
    },
    {
        "folder": "dataset/class_7_interiors",
        "queries": [
            "кухня советская квартира интерьер фото",
            "гостиная современная квартира интерьер фото",
            "ресторан зал столики интерьер фото",
            "офис рабочее место столы компьютеры фото",
            "магазин супермаркет прилавки фото",
            "школьный класс парты доска фото",
            "больничная палата коридор фото",
            "склад завод цех внутри фото",
            "гараж авторемонт внутри фото",
            "библиотека стеллажи книги фото",
        ],
    },
]

# ╔══════════════════════════════════════════════════════════════════╗
# ║                    КОД (не менять)                              ║
# ╚══════════════════════════════════════════════════════════════════╝

import statistics
import threading
import time
from concurrent.futures import as_completed, ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import random

from PIL import Image
import requests
from ddgs import DDGS
from tqdm import tqdm


# ──────────────────────── Фильтры ────────────────────────

def _px(img: Image.Image) -> list:
    """Совместимое получение пикселей (Pillow < 14 и >= 14)."""
    fn = getattr(img, "get_flattened_data", None) or img.getdata
    return list(fn())


def compute_phash(img: Image.Image) -> str:
    """Перцептивный хеш 64-бита."""
    img_gray = img.resize((64, 64), Image.Resampling.LANCZOS).convert("L")
    pixels = _px(img_gray)
    avg = sum(pixels) / len(pixels)
    bits = "".join("1" if p > avg else "0" for p in pixels)
    return hex(int(bits, 2))[2:].zfill(16)


def hamming_distance(h1: str, h2: str) -> int:
    h1, h2 = h1.ljust(16, "0"), h2.ljust(16, "0")
    return sum(a != b for a, b in zip(h1, h2))


_BAD_DOMAINS = {
    "shutterstock", "freepik", "depositphotos", "istockphoto", "gettyimages",
    "dreamstime", "alamy", "adobe.com/stock", "canva.com", "123rf.com",
    "vecteezy", "clipartmax", "clipart", "vectorstock", "flaticon",
    "openclipart", "svgrepo", "cleanpng", "pngwing", "pngtree",
    "kindpng", "stickpng", "purepng", "pngimg",
    "creazilla", "supercoloring", "getdrawings", "coloringpagesonly",
    "coloring", "coloringbook", "printablefree",
    "deviantart", "artstation", "pinterest",
}

_BAD_KEYWORDS = {
    "illustration", "clipart", "vector", "drawing", "cartoon",
    "sketch", "icon", "logo", "svg", "graphic", "artwork",
    "anime", "manga", "wallpaper", "coloring", "outline",
    "silhouette", "sticker", "emoji", "flat-design", "infographic",
    "render", "3d-model", "cgi", "generated", "ai-generated",
    "midjourney", "stable-diffusion", "dalle", "artificially",
    "png-transparent", "transparent-background", "cutout",
}


def is_url_suspicious(url: str) -> bool:
    u = url.lower()
    return any(d in u for d in _BAD_DOMAINS) or any(k in u for k in _BAD_KEYWORDS)


def is_monotone_background(img: Image.Image) -> bool:
    """Слишком много белых/чёрных пикселей => товарное фото на фоне."""
    small = img.resize((100, 100)).convert("RGB")
    pixels = _px(small)
    mono = sum(
        1 for r, g, b in pixels
        if (r > 220 and g > 220 and b > 220) or (r < 30 and g < 30 and b < 30)
    )
    return mono / len(pixels) > MONOTONE_BG_THRESHOLD


def is_low_detail(img: Image.Image) -> bool:
    """Иконки и рисунки имеют низкое стандартное отклонение яркости."""
    gray = img.resize((64, 64)).convert("L")
    pixels = _px(gray)
    try:
        return statistics.stdev(pixels) < LOW_DETAIL_THRESHOLD
    except Exception:
        return True


# ──────────────────────── Скачивание одного файла ────────────────────────

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def download_single_image(
    file_index: int,
    result: dict,
    save_dir: Path,
    existing_hashes: list,
    hashes_lock: threading.Lock,
) -> bool:
    """Скачивает, фильтрует и сохраняет одно изображение. Возвращает True при успехе."""
    try:
        img_url = result.get("image", "")
        if not img_url.startswith("http"):
            return False
        if is_url_suspicious(img_url):
            return False

        resp = requests.get(img_url, timeout=REQUEST_TIMEOUT, headers=_HEADERS)
        resp.raise_for_status()

        ct = resp.headers.get("Content-Type", "").lower()
        if any(t in ct for t in ("html", "text", "svg")):
            return False
        if len(resp.content) < MIN_FILE_SIZE_BYTES:
            return False

        buf = BytesIO(resp.content)
        try:
            probe = Image.open(buf)
            probe.verify()
        except Exception:
            return False

        buf.seek(0)
        img = Image.open(buf)

        if img.width < MIN_IMAGE_SIDE or img.height < MIN_IMAGE_SIDE:
            return False

        aspect = img.width / img.height
        if not (MIN_ASPECT_RATIO <= aspect <= MAX_ASPECT_RATIO):
            return False

        if img.mode != "RGB":
            img = img.convert("RGB")

        if is_monotone_background(img):
            return False
        if is_low_detail(img):
            return False

        # Дедупликация
        h = compute_phash(img)
        with hashes_lock:
            for eh in existing_hashes:
                if hamming_distance(h, eh) < HASH_HAMMING_THRESHOLD:
                    return False
            existing_hashes.append(h)

        # Ресайз и сохранение
        if img.width > MAX_IMAGE_SIDE or img.height > MAX_IMAGE_SIDE:
            img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)

        save_path = save_dir / f"{file_index:05d}.jpg"
        img.save(save_path, format="JPEG", quality=JPEG_QUALITY, optimize=True)
        return True

    except Exception:
        return False


# ──────────────────────── Хеши существующих файлов ────────────────────────

def load_existing_hashes(save_dir: Path) -> list:
    hashes = []
    for p in sorted(save_dir.glob("*.jpg"))[-HASH_HISTORY_LIMIT:]:
        try:
            img = Image.open(p).resize((64, 64), Image.Resampling.LANCZOS).convert("L")
            pixels = _px(img)
            avg = sum(pixels) / len(pixels)
            bits = "".join("1" if px > avg else "0" for px in pixels)
            hashes.append(hex(int(bits, 2))[2:].zfill(16))
        except Exception:
            continue
    return hashes


# ──────────────────────── Загрузка одного класса ────────────────────────

def download_class(folder: str, queries: list, class_label: str) -> int:
    save_dir = Path(folder)
    save_dir.mkdir(parents=True, exist_ok=True)

    existing_count = len(list(save_dir.glob("*.jpg")))
    if existing_count >= TARGET_PER_CLASS:
        tqdm.write(f"  ✓ Уже есть {existing_count}/{TARGET_PER_CLASS} — пропускаем")
        return existing_count

    existing_hashes = load_existing_hashes(save_dir)
    hashes_lock = threading.Lock()

    needed     = TARGET_PER_CLASS - existing_count
    downloaded = 0

    # Заголовок класса — печатаем ДО создания прогресс-бара, чтобы не дублировался
    tqdm.write(f"\n{'─' * 70}")
    tqdm.write(f"  КЛАСС {class_label}")
    tqdm.write(f"{'─' * 70}")

    # Прогресс-бар текущего класса
    pbar = tqdm(
        total=TARGET_PER_CLASS,
        initial=existing_count,
        desc=f"  {class_label}",
        unit="фото",
        colour="green",
        dynamic_ncols=True,
        position=1,
        leave=False,
        bar_format=(
            "{l_bar}{bar}| {n_fmt}/{total_fmt} фото "
            "[{elapsed}<{remaining}, {rate_fmt}]"
        ),
    )

    query_cycle = queries * 20
    random.shuffle(query_cycle)

    for q_idx, query in enumerate(query_cycle):
        if downloaded >= needed:
            break

        remaining = needed - downloaded
        region    = DDGS_REGIONS[q_idx % len(DDGS_REGIONS)]

        pbar.set_postfix_str(
            f"запрос #{q_idx + 1} | {region} | «{query[:35]}…»",
            refresh=True,
        )

        try:
            with DDGS() as ddgs:
                results = list(ddgs.images(
                    query=query,
                    limit=min(120, remaining * 3 + 40),
                    region=region,
                    safesearch="moderate",
                ))
        except Exception as e:
            tqdm.write(f"  ❌ DDGS: {e}")
            time.sleep(3)
            continue

        if not results:
            time.sleep(1)
            continue

        random.shuffle(results)
        next_idx = existing_count + downloaded

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {
                executor.submit(
                    download_single_image,
                    next_idx + i,
                    result,
                    save_dir,
                    existing_hashes,
                    hashes_lock,
                ): i
                for i, result in enumerate(results)
            }
            for future in as_completed(futures):
                if future.result():
                    downloaded += 1
                    pbar.update(1)
                    if downloaded >= needed:
                        break

        time.sleep(random.uniform(*PAUSE_BETWEEN_QUERIES))

    pbar.close()

    total  = existing_count + downloaded
    status = "🎉" if total >= TARGET_PER_CLASS else "⚠️ "
    tqdm.write(f"  {status} {class_label}: {total}/{TARGET_PER_CLASS} фото")
    return total


# ──────────────────────── MAIN ────────────────────────

if __name__ == "__main__":
    start = time.perf_counter()

    total_classes = len(CLASSES)
    total_target  = TARGET_PER_CLASS * total_classes

    print("=" * 70)
    print("🚀  Сборщик датасета реальных фотографий")
    print(f"🎯  Цель на класс  : {TARGET_PER_CLASS}")
    print(f"📦  Классов        : {total_classes}")
    print(f"🖼️   Всего фото     : {total_target}")
    print(f"🧵  Потоков        : {MAX_WORKERS}")
    print(f"📐  Мин. сторона   : {MIN_IMAGE_SIDE} px")
    print(f"📐  Макс. сторона  : {MAX_IMAGE_SIDE} px")
    print(f"💾  Мин. файл      : {MIN_FILE_SIZE_BYTES // 1000} КБ")
    print(f"🎨  Качество JPEG  : {JPEG_QUALITY}")
    print("=" * 70)

    # Общий прогресс-бар по классам
    overall = tqdm(
        total=total_classes,
        desc="Общий прогресс",
        unit="класс",
        colour="cyan",
        position=0,
        leave=True,
        dynamic_ncols=True,
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} классов [{elapsed}]",
    )

    for idx, cls in enumerate(CLASSES, 1):
        label = f"[{idx}/{total_classes}] {Path(cls['folder']).name}"

        try:
            download_class(
                folder=cls["folder"],
                queries=cls["queries"],
                class_label=label,
            )
        except Exception as e:
            tqdm.write(f"  ❌ Критическая ошибка в классе {idx}: {e}")

        overall.update(1)

    overall.close()

    elapsed    = time.perf_counter() - start
    h, rem     = divmod(int(elapsed), 3600)
    m, s       = divmod(rem, 60)

    print("\n" + "=" * 70)
    print("🎉  ВСЁ ЗАВЕРШЕНО!")
    print(f"⏱️   Время: {h} ч {m} мин {s} сек")
    print("=" * 70)