

# СБОРЩИК ДАТАСЕТА РЕАЛЬНЫХ ФОТОГРАФИЙ
# Все настройки — в блоке CONFIG ниже. Остальное не трогать.
#
# Зависимости:
# pip install pillow requests ddgs tqdm imagehash


# CONFIG

# --- Количество изображений ---
TARGET_PER_CLASS      = 7000   # Сколько фото нужно на каждый класс (5000–7000)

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

# --- Дедупликация (pHash через imagehash) ---
PHASH_HAMMING_THRESHOLD = 10    # Расстояние Хэмминга: < порога => дубликат
                                # Рекомендуемые значения: 8–12
HASH_HISTORY_LIMIT     = 7000   # Сколько хешей загружать из уже скачанных файлов
MAX_RESULTS_PER_QUERY  = 500   # Максимальное число скачиваемых изображений
RETRY_MULTIPLIER = 3  # сколько ещё раз повторить запросы

# --- Сетевые параметры ---
REQUEST_TIMEOUT        = 10     # Таймаут скачивания одного изображения (сек)
MAX_WORKERS            = 12     # Потоков для параллельной загрузки
PAUSE_BETWEEN_QUERIES  = (2.5, 4.5)  # Случайная пауза между запросами (мин, макс сек)
DDGS_REGIONS = ["ru-ru", "us-en", "wt-wt", "uk-en", "de-de", "fr-fr", "pl-pl", "au-en", "ca-en"]
# Ротация регионов поиска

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
            "хрущевки снаружи двор весна",
            "панельный дом девятиэтажка фото",
            "сталинка архитектура фото",
            "деревенский дом с печной трубой",
            "коттедж загородный дом фото",
            "небоскребы ночью огни города",
            "современный жилой комплекс фото",
            "старый кирпичный дом фасад",
            "заброшенное здание фото",
            "гаражный массив кооператив снаружи",
            "промзона заводские корпуса фото",
            "двор многоэтажки детская площадка",
            "Благовещенск жилые дома фото",
            "Москва спальные районы дома",
            "кремль снаружи фото",
            "исторический центр города дома",
            "высотки бизнес центр фото",
            "малоэтажная застройка поселок",
            "таунхаус современный фото",
            "церковь деревянная на улице фото",
            "мост и городская архитектура",
            "торговый центр здание снаружи",
            "школа здание снаружи фото",
            "больница корпус фото",
            "стадион снаружи вид",
            "вокзал железнодорожный фото",
            "многоквартирный дом фасад зима",
            "жилой дом панельный Новосибирск",
            "советский жилой квартал фото",
            "кирпичная пятиэтажка улица",
            "дом сталинской постройки",
            "загородный коттедж осень",
            "деревня изба фото",
            "монастырь снаружи фото",
            "университет здание фасад",
            "торгово-развлекательный центр",
            "многоэтажный паркинг снаружи",
            "новостройка жилой комплекс",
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
            "русская кухня борщ пельмени фото",
            "шашлык на столе фото",
            "блины со сметаной крупный план",
            "торт праздничный разрез фото",
            "суши сет роллы на тарелке",
            "пицца пепперони крупным планом",
            "стейк рибай с овощами",
            "салат оливье тарелка фото",
            "завтрак яичница тосты кофе",
            "обед бизнес ланч тарелка",
            "домашний ужин семья стол",
            "ресторанное блюдо подача фото",
            "десерт тирамису чизкейк",
            "мясная нарезка закуски стол",
            "рыба запеченная фото",
            "овощное рагу тарелка",
            "шаверма гирос фастфуд",
            "хот дог с картошкой фри",
            "мороженое десерт фото",
            "кофе латте с завтраком",
            "паста карбонара тарелка",
            "плов узбекский фото",
            "борщ тарелка крупный план",
            "котлеты с пюре тарелка",
            "пирожки выпечка домашняя",
            "бутерброды закуски фото",
            "пельмени на тарелке",
            "окрошка суп летний",
            "уха рыбный суп тарелка",
            "шоколадный торт кусок",
            "фрукты нарезка тарелка",
            "греческий салат тарелка",
            "лапша рамен тарелка",
            "стол с едой вечеринка",
            "завтрак в кафе фото",
            "гриль ребра барбекю",
            "вареники со сметаной",
            "пицца маргарита",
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
            "Toyota Probox на улице",
            "грузовик КАМАЗ самосвал фото",
            "автобус городской маршрутка",
            "легковой автомобиль на дороге",
            "черный внедорожник парковка",
            "спортивная машина на трассе",
            "старый ВАЗ Жигули классика",
            "Мерседес в городе фото",
            "строительная техника экскаватор",
            "военная техника танк фото",
            "самолет пассажирский аэропорт",
            "вертолет на взлетной площадке",
            "автомобиль зимой снег дорога",
            "машина летом на трассе",
            "такси желтая машина город",
            "грузовик фура на трассе",
            "парковка у ТЦ машины фото",
            "Lada Vesta на улице фото",
            "Hyundai Solaris город фото",
            "Kia Rio парковка фото",
            "автобус Лиаз маршрут",
            "троллейбус городской маршрут",
            "трамвай в городе фото",
            "пожарная машина выезд",
            "машина скорой помощи",
            "полицейский автомобиль",
            "тракторная техника поле",
            "мотоцикл на дороге фото",
            "велосипед на улице фото",
            "скутер мопед город",
            "автомобиль сзади трасса",
            "пробка дорожная машины",
            "автомобиль вид сбоку улица",
            "машина у подъезда двор",
            "Ford Focus на улице",
            "Volkswagen Polo парковка",
            "Renault Logan фото улица",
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
            "кот на подоконнике реальное фото",
            "собака лает на улице",
            "лошади на пастбище",
            "коровы на ферме лето",
            "медведь в лесу реальное фото",
            "лиса на снегу",
            "попугай в клетке",
            "аквариумные рыбки крупный план",
            "куры на деревенском дворе",
            "козы на ферме",
            "дельфин в море",
            "кит в океане фото",
            "птицы на ветке фото",
            "еж в лесу",
            "белка на дереве",
            "домашний хомяк фото",
            "волк в природе фото",
            "рысь в лесу",
            "олень в поле",
            "лось у реки фото",
            "утки на озере",
            "лебеди на воде",
            "орел в полете фото",
            "ворона в городе фото",
            "сова на ветке фото",
            "кот уличный фото",
            "щенок на улице",
            "котенок крупный план",
            "собака двор дом",
            "домашние животные вместе",
            "черепаха фото",
            "ящерица природа",
            "змея в природе",
            "лягушка у воды",
            "дикий кабан лес",
            "барсук в природе",
            "бобер у реки",
            "рысь охота фото",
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
            "хвойный лес сосны фото",
            "тропический пляж океан",
            "море волны берег",
            "горы Кавказ пейзаж",
            "тайга сибирский лес",
            "поле цветов летом",
            "озеро в лесу отражение",
            "водопад в горах фото",
            "зимний лес снегопад",
            "осенний лес золотые листья",
            "туман над рекой утро",
            "закат над морем",
            "рассвет в горах",
            "пляж тропический остров",
            "степь ковыль горизонт",
            "пустыня песок дюны",
            "джунгли тропики зелень",
            "тундра северный пейзаж",
            "ледник Байкал зима",
            "весенний лес почки",
            "берёзовая роща лето",
            "дубовая роща осень",
            "заснеженные горные вершины",
            "горная река ущелье",
            "морской закат горизонт",
            "утренний туман поле",
            "гроза молния природа",
            "радуга над полем",
            "звёздное небо ночь",
            "северное сияние фото",
            "осенний парк аллея",
            "весенние цветы луг",
            "заснеженный лес ели",
            "листопад осень парк",
            "ромашковое поле",
            "подсолнечное поле",
            "лавандовое поле",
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
            "улыбающийся мужчина портрет",
            "улыбающаяся женщина на улице",
            "группа людей на улице",
            "человек идет по улице полный рост",
            "рабочие на стройке",
            "девушка смеется реальное фото",
            "пожилые люди на скамейке",
            "дети играют во дворе",
            "семья за столом дома",
            "человек на фоне города",
            "портрет мужчины 30 лет",
            "женщина в парке осень",
            "студенты университет фото",
            "пенсионеры прогулка парк",
            "подростки компания улица",
            "мужчина в офисе фото",
            "женщина на работе фото",
            "человек с телефоном улица",
            "спортсмен бег парк",
            "велосипедист в городе",
            "туристы город достопримечательности",
            "ребенок с родителями парк",
            "бабушка внук двор",
            "дедушка в огороде",
            "мужчина в магазине",
            "женщина на рынке",
            "учитель класс школа",
            "полицейский на улице",
            "пожарный форма фото",
            "военный в форме",
            "повар на кухне",
            "водитель автобус",
            "дворник улица зима",
            "курьер велосипед город",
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
            "интерьер американского дома",
            "интерьер французского дома",
            "барокко интерьер дворец",
            "деревенский дом интерьер внутри",
            "классический интерьер гостиной",
            "современная кухня минимализм",
            "спальня в скандинавском стиле",
            "кабинет домашний офис",
            "интерьер ресторана уютный",
            "коридор в квартире фото",
            "ванная комната интерьер",
            "детская комната интерьер",
            "интерьер кафе кофейня",
            "торговый зал магазин",
            "банк операционный зал",
            "аэропорт терминал внутри",
            "вокзал зал ожидания",
            "кинотеатр зрительный зал",
            "театр сцена интерьер",
            "музей выставочный зал",
            "спортзал тренажеры интерьер",
            "бассейн крытый фото",
            "хостел общежитие номер",
            "отель гостиница номер",
            "интерьер старой квартиры",
            "интерьер сталинки внутри",
            "гостиная хрущевка интерьер",
            "коммунальная кухня фото",
            "рабочий цех завод внутри",
            "сервисный центр мастерская",
            "парикмахерская интерьер",
            "аптека внутри фото",
            "стоматология кабинет",
            "интерьер подъезда дом",
        ],
    },
]

# КОД

import statistics
import threading
import time
from concurrent.futures import as_completed, ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import random

import imagehash
from PIL import Image
import requests
from tqdm import tqdm

# Безопасный импорт исключения rate-limit (зависит от версии ddgs)
try:
    from ddgs import RatelimitException
except ImportError:
    RatelimitException = type("RatelimitException", (Exception,), {})

from ddgs import DDGS


# Потокобезопасный счётчик

class AtomicCounter:
    # Генерирует уникальные индексы файлов в многопоточной среде
    def __init__(self, start: int = 0):
        self._value = start
        self._lock = threading.Lock()

    def get_next(self) -> int:
        with self._lock:
            val = self._value
            self._value += 1
            return val


# pHash (imagehash)

def compute_phash(img: Image.Image) -> imagehash.ImageHash:

    # Перцептивный хеш через библиотеку imagehash.
    # Использует 2D-ДКТ (hash_size=8 - 64 бита).

    return imagehash.phash(img, hash_size=8)


def is_duplicate(new_hash: imagehash.ImageHash, existing_hashes: list) -> bool:
    # Возвращает True, если хеш слишком близок к одному из существующих
    return any(
        (new_hash - eh) < PHASH_HAMMING_THRESHOLD
        for eh in existing_hashes
    )


# Фильтры

def _px(img: Image.Image) -> list:
    fn = getattr(img, "get_flattened_data", None) or img.getdata
    return list(fn())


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
    small = img.resize((100, 100)).convert("RGB")
    pixels = _px(small)
    mono = sum(
        1 for r, g, b in pixels
        if (r > 220 and g > 220 and b > 220) or (r < 30 and g < 30 and b < 30)
    )
    return mono / len(pixels) > MONOTONE_BG_THRESHOLD


def is_low_detail(img: Image.Image) -> bool:
    gray = img.resize((64, 64)).convert("L")
    pixels = _px(gray)
    try:
        return statistics.stdev(pixels) < LOW_DETAIL_THRESHOLD
    except Exception:
        return True


# Скачивание одного файла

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
    file_lock: threading.Lock,
) -> bool:
    # Скачивает, фильтрует и сохраняет одно изображение. Возвращает True при успехе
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

        # Дедупликация через pHash (imagehash)
        h = compute_phash(img)
        with hashes_lock:
            if is_duplicate(h, existing_hashes):
                return False
            existing_hashes.append(h)

        # Ресайз
        if img.width > MAX_IMAGE_SIDE or img.height > MAX_IMAGE_SIDE:
            img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)

        # Атомарное сохранение
        with file_lock:
            save_path = save_dir / f"{file_index:05d}.jpg"
            idx = file_index
            while save_path.exists():
                idx += 1
                save_path = save_dir / f"{idx:05d}.jpg"
            img.save(save_path, format="JPEG", quality=JPEG_QUALITY, optimize=True)

        return True
    except Exception:
        return False


# Хеши существующих файлов

def load_existing_hashes(save_dir: Path) -> list:
    # Загружает pHash'и из уже скачанных файлов
    hashes = []
    for p in sorted(save_dir.glob("*.jpg"))[-HASH_HISTORY_LIMIT:]:
        try:
            img = Image.open(p)
            hashes.append(imagehash.phash(img, hash_size=8))
        except Exception:
            continue
    return hashes


# Загрузка одного класса

def download_class(folder: str, queries: list, class_label: str) -> int:
    save_dir = Path(folder)
    save_dir.mkdir(parents=True, exist_ok=True)

    existing_files = list(save_dir.glob("*.jpg"))
    existing_count = len(existing_files)
    if existing_count >= TARGET_PER_CLASS:
        tqdm.write(f"   Уже есть {existing_count}/{TARGET_PER_CLASS} — пропускаем")
        return existing_count

    existing_hashes = load_existing_hashes(save_dir)
    hashes_lock = threading.Lock()
    file_lock = threading.Lock()
    index_counter = AtomicCounter(start=existing_count)

    needed     = TARGET_PER_CLASS - existing_count
    downloaded = 0

    tqdm.write(f"\n{'─' * 70}")
    tqdm.write(f"  КЛАСС {class_label}")
    tqdm.write(f"{'─' * 70}")

    pbar = tqdm(
        total=TARGET_PER_CLASS,
        initial=existing_count,
        desc=f"  {class_label}",
        unit="фото",
        colour="green",
        dynamic_ncols=True,
        position=1,
        leave=False,
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} фото [{elapsed}<{remaining}, {rate_fmt}]",
    )

    # Много повторений цикла для достижения 5000–7000 фото
    query_cycle = queries * 50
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
            with DDGS(timeout=10) as ddgs:
                results = list(ddgs.images(
                    query=query,
                    limit=min(MAX_RESULTS_PER_QUERY, remaining * 3 + 40),
                    region=region,
                    safesearch="moderate",
                ))
        except RatelimitException:
            tqdm.write(f"  ️ Rate limit! Пауза 30 сек...")
            time.sleep(30)
            continue
        except Exception as e:
            tqdm.write(f"   DDGS: {e}")
            time.sleep(5)
            continue

        if not results:
            time.sleep(1)
            continue

        random.shuffle(results)

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {}
            for result in results:
                unique_idx = index_counter.get_next()
                futures[executor.submit(
                    download_single_image,
                    unique_idx,
                    result,
                    save_dir,
                    existing_hashes,
                    hashes_lock,
                    file_lock,
                )] = result

            for future in as_completed(futures):
                if future.result():
                    downloaded += 1
                    pbar.update(1)
                    if downloaded >= needed:
                        break

        time.sleep(random.uniform(*PAUSE_BETWEEN_QUERIES))

    pbar.close()

    final_count = len(list(save_dir.glob("*.jpg")))
    # Добавочный проход если не набрали

    if downloaded < needed:
        tqdm.write(f"    Набрано только {downloaded}/{needed}, запускаем повторный проход...")

        # Те же запросы но с другими регионами и большим лимитом
        retry_cycle = queries * RETRY_MULTIPLIER
        random.shuffle(retry_cycle)

        for q_idx, query in enumerate(retry_cycle):
            if downloaded >= needed:
                break

            remaining = needed - downloaded
            # Ротируем регионы в обратном порядке — другой пул результатов
            region = DDGS_REGIONS[-(q_idx % len(DDGS_REGIONS)) - 1]

            try:
                with DDGS(timeout=15) as ddgs:
                    results = list(ddgs.images(
                        query=query,
                        limit=min(MAX_RESULTS_PER_QUERY, remaining * 5 + 80),
                        region=region,
                        safesearch="off",  # расширяем фильтр
                    ))
            except RatelimitException:
                tqdm.write(f"  ️  Rate limit в повторном проходе, пауза 60 сек...")
                time.sleep(60)
                continue
            except Exception as e:
                tqdm.write(f"   DDGS повторный проход: {e}")
                time.sleep(5)
                continue

            if not results:
                continue

            random.shuffle(results)

            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                futures = {}
                for result in results:
                    unique_idx = index_counter.get_next()
                    futures[executor.submit(
                        download_single_image,
                        unique_idx, result, save_dir,
                        existing_hashes, hashes_lock, file_lock,
                    )] = result

                for future in as_completed(futures):
                    if future.result():
                        downloaded += 1
                        pbar.update(1)
                        if downloaded >= needed:
                            break

            time.sleep(random.uniform(*PAUSE_BETWEEN_QUERIES))

    if downloaded < needed:
        tqdm.write(f"   Не удалось набрать {needed} фото даже после повторного прохода")
    return final_count


# MAIN

if __name__ == "__main__":
    start = time.perf_counter()

    total_classes = len(CLASSES)
    total_target  = TARGET_PER_CLASS * total_classes

    print("=" * 70)
    print("  Сборщик датасета реальных фотографий")
    print(f"  Цель на класс  : {TARGET_PER_CLASS}")
    print(f"  Классов        : {total_classes}")
    print(f"   Всего фото     : {total_target}")
    print(f"  Потоков        : {MAX_WORKERS}")
    print(f"  Мин. сторона   : {MIN_IMAGE_SIDE} px")
    print(f"  Макс. сторона  : {MAX_IMAGE_SIDE} px")
    print(f"  Мин. файл      : {MIN_FILE_SIZE_BYTES // 1000} КБ")
    print(f"  Качество JPEG  : {JPEG_QUALITY}")
    print(f"  pHash порог    : {PHASH_HAMMING_THRESHOLD} бит")
    print("=" * 70)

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
            tqdm.write(f"   Критическая ошибка в классе {idx}: {e}")

        overall.update(1)

    overall.close()

    elapsed = time.perf_counter() - start
    h, rem  = divmod(int(elapsed), 3600)
    m, s    = divmod(rem, 60)

    print("\n" + "=" * 70)
    print("  ВСЁ ЗАВЕРШЕНО!")
    print(f"   Время: {h} ч {m} мин {s} сек")
    print("=" * 70)