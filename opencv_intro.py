"""
OpenCV в Python. Часть 1 — Введение.
Полный пример, основанный на учебном материале.

Что демонстрирует скрипт:
1. Импорт библиотеки cv2.
2. Создание тестового изображения (если girl.jpg отсутствует).
3. Загрузка изображения в цветном и сером режимах (cv2.imread).
4. Отображение изображений в окнах (cv2.imshow, cv2.waitKey).
5. Сохранение изображений (cv2.imwrite).
6. Получение размеров через атрибут shape.
7. Доступ к пикселям и изменение их значений (порядок каналов BGR).
"""

import cv2
import numpy as np
import os

TEST_IMAGE = "girl.jpg"
GRAY_IMAGE = "graygirl.jpg"


def create_test_image(path: str, size: tuple = (300, 400)):
    """
    Создаёт тестовое цветное изображение size=(ширина, высота).
    Формат BGR (как в OpenCV). Рисует цветные блоки и градиент,
    чтобы было наглядно видеть работу с пикселями.
    """
    width, height = size
    # Чёрное изображение: высота x ширина x 3 канала (uint8)
    img = np.zeros((height, width, 3), dtype=np.uint8)

    # Заливка градиентом по синему каналу
    for y in range(height):
        for x in range(width):
            img[y, x] = (
                int(255 * x / width),   # Blue
                int(255 * y / height),  # Green
                128                     # Red (константа)
            )

    # Цветные квадраты в углах (BGR)
    img[10:60, 10:60] = (255, 0, 0)      # Синий (в терминах OpenCV BGR = чистый синий)
    img[10:60, width - 60:width - 10] = (0, 255, 0)  # Зелёный
    img[height - 60:height - 10, 10:60] = (0, 0, 255)  # Красный
    img[height - 60:height - 10, width - 60:width - 10] = (255, 255, 255)  # Белый

    cv2.imwrite(path, img)
    print(f"Тестовое изображение создано: {path} ({width}x{height})")
    return img


def loading_displaying_saving():
    """
    Загрузка, отображение и сохранение изображения.
    """
    # Если нет исходного файла — создаём его
    if not os.path.exists(TEST_IMAGE):
        create_test_image(TEST_IMAGE)

    # 1. Загрузка в оттенках серого (2D массив)
    img_gray = cv2.imread(TEST_IMAGE, cv2.IMREAD_GRAYSCALE)

    # 2. Загрузка в цветном режиме по умолчанию (3D массив, BGR)
    img_color = cv2.imread(TEST_IMAGE, cv2.IMREAD_COLOR)

    if img_gray is None or img_color is None:
        print("Ошибка: не удалось загрузить изображение.")
        return

    # 3. Отображение
    cv2.imshow("girl gray", img_gray)
    cv2.imshow("girl color", img_color)
    # waitKey(0) — окно закроется только после нажатия любой клавиши
    cv2.waitKey(0)

    # 4. Сохранение серого изображения
    cv2.imwrite(GRAY_IMAGE, img_gray)
    print(f"Серое изображение сохранено: {GRAY_IMAGE}")

    # Закрываем все окна OpenCV
    cv2.destroyAllWindows()


def image_info_and_pixels():
    """
    Атрибут shape и доступ к пикселям.
    Важно: OpenCV хранит каналы в порядке BGR (Blue, Green, Red),
    а не RGB.
    """
    img = cv2.imread(TEST_IMAGE, cv2.IMREAD_COLOR)
    if img is None:
        print("Ошибка: изображение не найдено.")
        return

    # shape: (высота, ширина, количество каналов)
    print("Размеры изображения:")
    print("  Высота:  " + str(img.shape[0]))
    print("  Ширина:  " + str(img.shape[1]))
    print("  Каналов: " + str(img.shape[2]))

    # Чтение пикселя в точке (x=0, y=0). В OpenCV индексация [y, x].
    (b, g, r) = img[0, 0]
    print("\nПиксель (0, 0) до изменения:")
    print("  Красный:   {}, Зелёный: {}, Синий: {}".format(r, g, b))

    # Изменение пикселя (0, 0) на чисто синий (в BGR: 255, 0, 0)
    img[0, 0] = (255, 0, 0)
    (b, g, r) = img[0, 0]
    print("\nПиксель (0, 0) после установки в (255, 0, 0) [BGR]:")
    print("  Красный:   {}, Зелёный: {}, Синий: {}".format(r, g, b))

    # Демонстрация с серым изображением: shape имеет только 2 измерения
    img_gray = cv2.imread(TEST_IMAGE, cv2.IMREAD_GRAYSCALE)
    print("\nСерое изображение shape:", img_gray.shape)
    print("  img_gray.shape[2] недоступно (2D массив).")


def main():
    print("=== OpenCV в Python. Часть 1 — Введение ===\n")

    # Проверка версии OpenCV
    print("Версия OpenCV:", cv2.__version__, "\n")

    loading_displaying_saving()
    print("-" * 50)
    image_info_and_pixels()
    print("-" * 50)
    print("Готово. Все окна закрыты.")


if __name__ == "__main__":
    main()