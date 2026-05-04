import time
from concurrent.futures import as_completed, ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import random
from PIL import Image
import requests
from ddgs import DDGS


def download_single_image(i: int, result: dict, save_dir: Path, existing_hashes: list) -> tuple:
    """
    Скачивает изображение с проверкой на визуальные дубликаты
    Returns: (success: bool, image_hash: str or None)
    """
    try:
        img_url = result.get("image")
        if not img_url or not img_url.startswith("http"):
            return False, None

        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = requests.get(img_url, timeout=15, headers=headers)
        response.raise_for_status()

        # Проверка Content-Type
        content_type = response.headers.get('Content-Type', '').lower()
        if 'html' in content_type or 'text' in content_type:
            return False, None

        img = Image.open(BytesIO(response.content))

        # ФИЛЬТР: Реальные фото
        url_lower = img_url.lower()
        exclude_keywords = [
            'illustration', 'clipart', 'vector', 'drawing', 'cartoon',
            'sketch', 'icon', 'logo', 'svg', 'graphic', 'artwork',
            'shutterstock', 'freepik', 'depositphotos', 'istock'
        ]
        if any(keyword in url_lower for keyword in exclude_keywords):
            return False, None

        # ФИЛЬТР ПО РАЗМЕРУ (снижен до 400 для большего количества)
        if img.width < 400 or img.height < 400:
            return False, None

        # Соотношение сторон
        aspect_ratio = img.width / img.height
        if aspect_ratio < 0.4 or aspect_ratio > 2.5:
            return False, None

        img.verify()
        img = Image.open(BytesIO(response.content))

        # Конвертация в RGB
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        # Проверка на визуальные дубликаты (упрощенная)
        img_for_hash = img.resize((64, 64), Image.Resampling.LANCZOS)
        img_gray = img_for_hash.convert("L")
        pixels = list(img_gray.getdata())
        avg = sum(pixels) / len(pixels)
        bits = ''.join('1' if p > avg else '0' for p in pixels)
        current_hash = hex(int(bits, 2))[2:]

        # Проверяем похожие хеши
        for existing_hash in existing_hashes:
            # Простая проверка на похожие хеши
            if sum(a != b for a, b in zip(current_hash.ljust(64, '0'), existing_hash.ljust(64, '0'))) < 8:
                return False, None  # Слишком похоже

        # Сохранение
        file_path = save_dir / f"{i:04d}.jpg"
        img.save(file_path, format="JPEG", quality=90, optimize=True)

        return True, current_hash

    except Exception:
        return False, None


def create_query_variations(base_query: str, attempt: int) -> list:
    """Создаёт несколько вариаций запроса для разнообразия"""

    # Базовые модификаторы
    modifiers = [
        "professional photo", "high resolution", "HD quality",
        "realistic", "natural lighting", "outdoor", "street photography",
        "candid", "documentary style", "authentic",
        "2023", "2024", "modern", "contemporary"
    ]

    # Исключения
    exclude = "-illustration -clipart -vector -drawing -cartoon -sketch -icon -logo"

    variations = []

    # Вариация 1: Базовый запрос
    variations.append(f"{base_query} {exclude}")

    # Вариация 2: С модификатором
    if attempt > 1:
        mod = random.choice(modifiers)
        variations.append(f"{base_query} {mod} {exclude}")

    # Вариация 3: С другим модификатором
    if attempt > 3:
        mod = random.choice([m for m in modifiers if m not in variations])
        variations.append(f"{base_query} {mod} photography {exclude}")

    # Вариация 4: Упрощённый запрос
    if attempt > 5:
        simple_query = ' '.join(base_query.split()[:3])
        variations.append(f"{simple_query} photo {exclude}")

    return variations


def download_images_ddgs(query: str, save_dir: Path, target_count: int, max_workers: int = 8):
    """
    Скачивает target_count изображений через DuckDuckGo
    """
    save_dir.mkdir(parents=True, exist_ok=True)

    # Считаем существующие файлы
    existing_files = sorted(save_dir.glob("*.jpg"))
    existing_count = len(existing_files)

    if existing_count >= target_count:
        print(f"✓ Уже есть {existing_count} изображений (цель: {target_count})")
        return existing_count

    # Собираем хеши существующих изображений
    existing_hashes = []
    for img_path in existing_files[-50:]:  # Проверяем последние 50
        try:
            img = Image.open(img_path).resize((64, 64), Image.Resampling.LANCZOS).convert("L")
            pixels = list(img.getdata())
            avg = sum(pixels) / len(pixels)
            bits = ''.join('1' if p > avg else '0' for p in pixels)
            existing_hashes.append(hex(int(bits, 2))[2:])
        except:
            continue

    needed = target_count - existing_count
    print(f"🎯 Цель: {target_count} изображений")
    print(f"✓ Уже есть: {existing_count}")
    print(f"📥 Нужно скачать: {needed}\n")

    downloaded_in_session = 0
    attempt = 1
    max_attempts = 5000  # Больше попыток
    total_searched = 0

    while downloaded_in_session < needed and attempt <= max_attempts:
        remaining = needed - downloaded_in_session

        # Создаём вариации запросов
        query_variations = create_query_variations(query, attempt)
        current_query = query_variations[(attempt - 1) % len(query_variations)]

        print(f"\n{'=' * 60}")
        print(f"🔄 Попытка #{attempt}/{max_attempts}")
        print(f"📊 Осталось: {remaining}")
        print(f"🔍 Запрос: {current_query[:70]}...")
        print('=' * 60)

        try:
            with DDGS() as ddgs:
                # Запрашиваем больше, чем нужно
                search_limit = min(100, int(remaining * 2.5) + 30)

                # Меняем регион для разнообразия
                regions = ["ru-ru", "us-en", "de-de", "fr-fr"]
                region = regions[(attempt - 1) % len(regions)]

                results = list(ddgs.images(
                    query=current_query,
                    limit=search_limit,
                    region=region,
                    safesearch="moderate"
                ))

            if not results:
                print("❌ Не найдено изображений")
                attempt += 1
                time.sleep(1)
                continue

            total_searched += len(results)
            print(f"🔍 Найдено: {len(results)} результатов")
            print(f"🌍 Регион: {region}")
            print(f"🚀 Загрузка ({max_workers} потоков)...\n")

            next_index = existing_count + downloaded_in_session

            # Скачиваем параллельно
            success = 0
            new_hashes = []

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = []
                for i, result in enumerate(results):
                    file_idx = next_index + i
                    future = executor.submit(
                        download_single_image,
                        file_idx,
                        result,
                        save_dir,
                        existing_hashes + new_hashes
                    )
                    futures.append(future)

                for future in as_completed(futures):
                    success_flag, img_hash = future.result()
                    if success_flag:
                        success += 1
                        downloaded_in_session += 1
                        if img_hash:
                            new_hashes.append(img_hash)

                        current_total = existing_count + downloaded_in_session
                        print(f"✓ [{current_total}/{target_count}] (+{success})", end='\r')

            print(f"\n✅ Скачано: {success} из {len(results)}")

            if downloaded_in_session >= needed:
                break

            attempt += 1
            time.sleep(1.5)  # Пауза между запросами

        except Exception as e:
            print(f"❌ Ошибка: {type(e).__name__}: {e}")
            attempt += 1
            time.sleep(2)

    total = existing_count + downloaded_in_session
    print(f"\n{'=' * 60}")
    if total >= target_count:
        print(f"🎉 ГОТОВО! Скачано: {total}/{target_count} РЕАЛЬНЫХ ФОТО")
    else:
        print(f"⚠️  Скачано: {total}/{target_count}")
        print(f"   DuckDuckGo вернул недостаточно уникальных изображений")
    print(f"📁 Папка: {save_dir.absolute()}")
    print(f"📊 Всего запрошено: {total_searched} изображений")
    print('=' * 60)

    return total


# ==================== ЗАПУСК ====================
if __name__ == "__main__":
    start = time.perf_counter()

    queries = [
        "здания архитектура современные небоскребы исторические фасады город",
        "животные кошки собаки дикие wildlife портреты естественная среда",
        "рестораны еда блюда фудфотография гастрономия свежие продукты",
        "машины автомобили спорткары движение город парковка экстерьер",
        "люди полный рост улица прогулка позы уличная мода candid",
        "лица портреты люди эмоции крупный план естественное освещение",
        "природа пейзажи горы лес озеро океан закат рассвет ландшафты"
    ]

    folders = [
        "dataset/class_1_buildings_architecture",
        "dataset/class_2_animals",
        "dataset/class_3_food_restaurants",
        "dataset/class_4_cars_vehicles",
        "dataset/class_5_people_fullbody",
        "dataset/class_6_faces_portraits",
        "dataset/class_7_nature_landscapes"
    ]

    print("🚀 Запуск скачивания через DuckDuckGo...\n")
    print("=" * 70)

    TARGET_COUNT = 5000  # 👈 ИЗМЕНИТЕ ПОД ВАШИ НУЖДЫ

    for idx, (folder, query) in enumerate(zip(folders, queries), 1):
        folder_path = Path(folder)

        print(f"\n{'=' * 70}")
        print(f"КЛАСС {idx}/{len(folders)}")
        print(f"📁 Папка: {folder_path}")
        print(f"🔍 Запрос: «{query[:60]}...»")
        print(f"🎯 Цель: {TARGET_COUNT} изображений")
        print('=' * 70)

        try:
            download_images_ddgs(query, folder_path, TARGET_COUNT, max_workers=8)
        except Exception as e:
            print(f"❌ Критическая ошибка: {e}\n")
            continue

    # Итоговое время
    end = time.perf_counter()
    elapsed = end - start

    hours = int(elapsed // 3600)
    minutes = int((elapsed % 3600) // 60)
    seconds = elapsed % 60

    print("\n" + "=" * 70)
    print("🎉 ВСЁ ЗАВЕРШЕНО!")
    print(f"⏱️  Общее время: {hours} ч {minutes} мин {seconds:.2f} сек")
    print(f"📊 Всего классов: {len(folders)}")
    print(f"🎯 Цель на класс: {TARGET_COUNT}")
    print("=" * 70)