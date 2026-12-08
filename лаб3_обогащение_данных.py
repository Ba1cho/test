"""
Лабораторная работа №3
Тема: Обогащение данных (Data Enrichment)
Цель: Научиться обогащать существующие структурированные данные
      дополнительными атрибутами: геолокацией, категоризацией,
      расчётом производных показателей, очисткой и нормализацией.
"""

import csv
import json
import re
from datetime import date


EMPLOYEES = [
    {"fio": "Иванов Иван Иванович", "age": 35, "position": "программист",
     "city": "Москва", "phone": "+7-900-123-45-67", "hire_date": "2018-05-12"},
    {"fio": "Петрова Мария Сергеевна", "age": 28, "position": "аналитик",
     "city": "Санкт-Петербург", "phone": "+7-905-987-65-43", "hire_date": "2020-03-20"},
    {"fio": "Сидоров Алексей Дмитриевич", "age": 42, "position": "менеджер",
     "city": "Екатеринбург", "phone": "+7-910-555-00-11", "hire_date": "2015-11-03"},
    {"fio": "Кузнецова Елена Васильевна", "age": 31, "position": "дизайнер",
     "city": "Новосибирск", "phone": "+7-920-111-22-33", "hire_date": "2019-07-15"},
    {"fio": "Попов Дмитрий Андреевич", "age": 29, "position": "программист",
     "city": "Казань", "phone": "+7-930-444-55-66", "hire_date": "2021-01-10"},
]


CITY_DIRECTORY = {
    "Москва": {"lat": 55.7558, "lon": 37.6173, "timezone": "UTC+3", "region": "Центральный"},
    "Санкт-Петербург": {"lat": 59.9390, "lon": 30.3157, "timezone": "UTC+3", "region": "Северо-Западный"},
    "Екатеринбург": {"lat": 56.8389, "lon": 60.6052, "timezone": "UTC+5", "region": "Уральский"},
    "Новосибирск": {"lat": 55.0302, "lon": 82.9204, "timezone": "UTC+7", "region": "Сибирский"},
    "Казань": {"lat": 55.7961, "lon": 49.1064, "timezone": "UTC+3", "region": "Приволжский"},
}


POSITION_DIRECTORY = {
    "программист": {"category": "IT", "level": "middle", "salary_min": 120000, "salary_max": 250000},
    "аналитик": {"category": "Аналитика", "level": "middle", "salary_min": 90000, "salary_max": 160000},
    "менеджер": {"category": "Управление", "level": "senior", "salary_min": 100000, "salary_max": 180000},
    "дизайнер": {"category": "Дизайн", "level": "middle", "salary_min": 80000, "salary_max": 140000},
}

def clean_phone(phone: str) -> str:
    cleaned = re.sub(r"[^\d+]", "", phone)
    return cleaned


def normalize_fio(fio: str) -> dict:
    parts = fio.strip().split()
    if len(parts) == 3:
        return {"surname": parts[0], "name": parts[1], "patronymic": parts[2]}
    return {"surname": parts[0] if len(parts) > 0 else "",
            "name": parts[1] if len(parts) > 1 else "",
            "patronymic": parts[2] if len(parts) > 2 else ""}


def clean_data(employees: list[dict]) -> list[dict]:
    cleaned = []
    for e in employees:
        cleaned.append({
            "fio": e["fio"],
            "fio_parts": normalize_fio(e["fio"]),
            "age": e["age"],
            "position": e["position"].strip().lower(),
            "city": e["city"].strip(),
            "phone_raw": e["phone"],
            "phone_clean": clean_phone(e["phone"]),
            "hire_date": e["hire_date"],
        })
    return cleaned


def enrich_geolocation(employees: list[dict]) -> list[dict]:
    enriched = []
    for e in employees:
        city_info = CITY_DIRECTORY.get(e["city"], {})
        enriched.append({**e,
                         "latitude": city_info.get("lat"),
                         "longitude": city_info.get("lon"),
                         "timezone": city_info.get("timezone"),
                         "region": city_info.get("region")})
    return enriched


def enrich_position_info(employees: list[dict]) -> list[dict]:
    enriched = []
    for e in employees:
        pos_info = POSITION_DIRECTORY.get(e["position"], {
            "category": "Прочее", "level": "unknown",
            "salary_min": 0, "salary_max": 0
        })
        enriched.append({**e,
                         "position_category": pos_info["category"],
                         "position_level": pos_info["level"],
                         "salary_min": pos_info["salary_min"],
                         "salary_max": pos_info["salary_max"],
                         "salary_avg": (pos_info["salary_min"] + pos_info["salary_max"]) // 2})
    return enriched


def enrich_derived_fields(employees: list[dict]) -> list[dict]:
    today = date.today()
    enriched = []
    for e in employees:
        hire = date.fromisoformat(e["hire_date"])
        years_exp = today.year - hire.year - ((today.month, today.day) < (hire.month, hire.day))
        if e["age"] < 25:
            age_group = "молодёжь (до 25)"
        elif e["age"] < 35:
            age_group = "молодые специалисты (25-34)"
        elif e["age"] < 45:
            age_group = "зрелые специалисты (35-44)"
        else:
            age_group = "старшее поколение (45+)"
        enriched.append({**e,
                         "experience_years": years_exp,
                         "age_group": age_group})
    return enriched


def enrich_pipeline(employees: list[dict]) -> list[dict]:
    data = clean_data(employees)
    data = enrich_geolocation(data)
    data = enrich_position_info(data)
    data = enrich_derived_fields(data)
    return data

def save_enriched_csv(data: list[dict], filename: str = "employees_enriched.csv"):
    if not data:
        return
    # Сначала расплющиваем все строки, потом определяем поле по объединённому множеству ключей
    flat_rows = []
    all_keys = set()
    for row in data:
        flat = {}
        for k, v in row.items():
            if isinstance(v, dict):
                for subk, subv in v.items():
                    flat[f"{k}_{subk}"] = subv
            else:
                flat[k] = v
        flat_rows.append(flat)
        all_keys.update(flat.keys())
    fieldnames = sorted(all_keys)
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flat_rows)
    print(f"[OK] Обогащённые данные сохранены в CSV: {filename}")


def save_enriched_json(data: list[dict], filename: str = "employees_enriched.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[OK] Обогащённые данные сохранены в JSON: {filename}")


def main():
    print("=" * 60)
    print("Лабораторная работа №3: Обогащение данных")
    print("=" * 60)

    print("\n[1] Исходные данные:")
    for e in EMPLOYEES:
        print("   ", e)

    print("\n[2] Очистка и нормализация...")
    cleaned = clean_data(EMPLOYEES)
    for e in cleaned[:2]:
        print("   ", e)

    print("\n[3] Геообогащение (координаты, регион, часовой пояс)...")
    geo = enrich_geolocation(cleaned)
    for e in geo[:2]:
        print("   ", {k: e[k] for k in ("city", "latitude", "longitude", "timezone", "region")})

    print("\n[4] Категоризация должностей и зарплат...")
    pos = enrich_position_info(geo)
    for e in pos[:2]:
        print("   ", {k: e[k] for k in ("position", "position_category", "position_level", "salary_avg")})

    print("\n[5] Расчёт стажа и возрастных групп...")
    derived = enrich_derived_fields(pos)
    for e in derived[:2]:
        print("   ", {k: e[k] for k in ("hire_date", "experience_years", "age_group")})

    print("\n[6] Итоговый конвейер обогащения...")
    final = enrich_pipeline(EMPLOYEES)
    print(f"   Всего обогащено записей: {len(final)}")

    print("\n[7] Сохранение результатов...")
    save_enriched_csv(final, "employees_enriched.csv")
    save_enriched_json(final, "employees_enriched.json")

    print("\nПример полностью обогащённой записи:")
    print(json.dumps(final[0], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()