"""
Лабораторная работа №5
Тема: Продвинутое обогащение данных (NLP, внешние API, интеллектуальный анализ)
Цель: Научиться обогащать данные текстовым анализом (NLP),
      подключаться к внешним источникам (API) для получения доп. данных,
      а также выполнять кластеризацию и сегментацию клиентов/сотрудников.
"""

import csv
import json
import re
from datetime import date
from collections import Counter


EMPLOYEES = [
    {"fio": "Иванов Иван Иванович", "age": 35, "position": "программист",
     "city": "Москва", "position_category": "IT", "position_level": "middle",
     "salary_avg": 185000, "experience_years": 6, "age_group": "зрелые специалисты (35-44)",
     "region": "Центральный"},
    {"fio": "Петрова Мария Сергеевна", "age": 28, "position": "аналитик",
     "city": "Санкт-Петербург", "position_category": "Аналитика", "position_level": "middle",
     "salary_avg": 125000, "experience_years": 4, "age_group": "молодые специалисты (25-34)",
     "region": "Северо-Западный"},
    {"fio": "Сидоров Алексей Дмитриевич", "age": 42, "position": "менеджер",
     "city": "Екатеринбург", "position_category": "Управление", "position_level": "senior",
     "salary_avg": 140000, "experience_years": 8, "age_group": "зрелые специалисты (35-44)",
     "region": "Уральский"},
    {"fio": "Кузнецова Елена Васильевна", "age": 31, "position": "дизайнер",
     "city": "Новосибирск", "position_category": "Дизайн", "position_level": "middle",
     "salary_avg": 110000, "experience_years": 5, "age_group": "молодые специалисты (25-34)",
     "region": "Сибирский"},
    {"fio": "Попов Дмитрий Андреевич", "age": 29, "position": "программист",
     "city": "Казань", "position_category": "IT", "position_level": "middle",
     "salary_avg": 185000, "experience_years": 3, "age_group": "молодые специалисты (25-34)",
     "region": "Приволжский"},
]


MANAGER_COMMENTS = {
    "Иванов Иван Иванович": "Отличный разработчик, быстро разбирается в сложных задачах, "
                            "всегда соблюдает дедлайны. Отлично работает в команде.",
    "Петрова Мария Сергеевна": "Аналитические способности на высоте, умеет находить "
                               "закономерности в данных. Нужно чуть больше инициативы.",
    "Сидоров Алексей Дмитриевич": "Опытный менеджер, хорошо строит процессы. "
                                  "Иногда допускает задержки в отчётах.",
    "Кузнецова Елена Васильевна": "Талантливый дизайнер с оригинальным стилем. "
                                  "Быстро осваивает новые инструменты.",
    "Попов Дмитрий Андреевич": "Молодой но амбициозный программист. Пока не хватает опыта, "
                               "но обучается очень быстро.",
}


SKILLS_API = {
    "программист": ["Python", "Java", "SQL", "Git", "Docker"],
    "аналитик": ["SQL", "Python", "Excel", "Power BI", "Статистика"],
    "менеджер": ["Управление проектами", "Переговоры", "Планирование", "CRM"],
    "дизайнер": ["Figma", "Photoshop", "Illustrator", "UI/UX", "Типографика"],
}

POSITIVE_WORDS = {"отличн", "хорош", "талантлив", "быстро", "высок", "умеет", "оригинальн", "амбициозн"}
NEGATIVE_WORDS = {"задержк", "не хват", "проблем", "медленн", "хуже", "ошибк"}


def analyze_sentiment(text: str) -> dict:
    text_lower = text.lower()
    pos_count = sum(1 for w in POSITIVE_WORDS if w in text_lower)
    neg_count = sum(1 for w in NEGATIVE_WORDS if w in text_lower)
    if pos_count > neg_count:
        sentiment = "положительная"
        score = pos_count - neg_count
    elif neg_count > pos_count:
        sentiment = "отрицательная"
        score = -(neg_count - pos_count)
    else:
        sentiment = "нейтральная"
        score = 0
    return {"sentiment": sentiment, "score": score}


def extract_keywords(text: str, top_n: int = 5) -> list[str]:
    words = re.findall(r"[а-яёa-z]+", text.lower())
    stopwords = {"и", "в", "во", "не", "на", "с", "по", "к", "от", "из", "за",
                 "для", "под", "над", "при", "без", "о", "об", "а", "но",
                 "или", "да", "как", "что", "который", "этот", "она", "он",
                 "они", "мы", "я", "вы", "есть", "быть", "можно", "нужно"}
    filtered = [w for w in words if w not in stopwords and len(w) > 3]
    counter = Counter(filtered)
    return [w for w, _ in counter.most_common(top_n)]


def nlp_enrichment(employees: list[dict]) -> list[dict]:
    enriched = []
    for e in employees:
        fio = e["fio"]
        comment = MANAGER_COMMENTS.get(fio, "")
        sentiment = analyze_sentiment(comment)
        keywords = extract_keywords(comment)
        enriched.append({**e,
                         "manager_comment": comment,
                         "comment_sentiment": sentiment["sentiment"],
                         "comment_score": sentiment["score"],
                         "comment_keywords": keywords})
    return enriched


def enrich_skills_from_api(employees: list[dict]) -> list[dict]:
    enriched = []
    for e in employees:
        position = e.get("position", "")
        skills = SKILLS_API.get(position, [])
        enriched.append({**e, "skills": skills})
    return enriched


def enrich_regional_salary(employees: list[dict]) -> list[dict]:
    enriched = []
    for e in employees:
        region = e.get("region", "")
        coef = REGION_SALARY_API.get(region, 1.0)
        base = e.get("salary_avg", 0)
        enriched.append({**e,
                         "region_coefficient": coef,
                         "salary_regional_adjusted": int(base * coef)})
    return enriched


REGION_SALARY_API = {
    "Центральный": 1.15,
    "Северо-Западный": 1.05,
    "Уральский": 0.95,
    "Сибирский": 0.90,
    "Приволжский": 0.92,
}


def segment_employees(employees: list[dict]) -> list[dict]:
    salaries = [e.get("salary_avg", 0) for e in employees]
    s_min, s_max = min(salaries), max(salaries)
    s_range = s_max - s_min if s_max > s_min else 1

    segmented = []
    for e in employees:
        age = e.get("age", 0)
        exp = e.get("experience_years", 0)
        sal = e.get("salary_avg", 0)

        if age < 30:
            age_segment = "молодой"
        elif age < 45:
            age_segment = "зрелый"
        else:
            age_segment = "пожилой"

        if exp < 3:
            exp_segment = "junior"
        elif exp < 7:
            exp_segment = "middle"
        else:
            exp_segment = "senior"

        if sal < s_min + s_range / 3:
            salary_segment = "низкая"
        elif sal < s_min + 2 * s_range / 3:
            salary_segment = "средняя"
        else:
            salary_segment = "высокая"

        segmented.append({**e,
                          "age_segment": age_segment,
                          "experience_segment": exp_segment,
                          "salary_segment": salary_segment,
                          "cluster": f"{age_segment}_{exp_segment}_{salary_segment}"})
    return segmented


def generate_segment_report(employees: list[dict]) -> dict:
    report = {}
    for e in employees:
        cluster = e.get("cluster", "unknown")
        if cluster not in report:
            report[cluster] = {"count": 0, "employees": [], "avg_salary": 0}
        report[cluster]["count"] += 1
        report[cluster]["employees"].append(e["fio"])
        report[cluster]["avg_salary"] += e.get("salary_avg", 0)

    for cluster in report:
        cnt = report[cluster]["count"]
        report[cluster]["avg_salary"] = report[cluster]["avg_salary"] // cnt if cnt else 0

    return report


def save_enriched_csv(data: list[dict], filename: str = "employees_lab5_enriched.csv"):
    if not data:
        return
    fieldnames = list(data[0].keys())
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            flat = {}
            for k, v in row.items():
                if isinstance(v, list):
                    flat[k] = "; ".join(map(str, v))
                else:
                    flat[k] = v
            writer.writerow(flat)
    print(f"[OK] Сохранено в CSV: {filename}")


def save_enriched_json(data: list[dict], filename: str = "employees_lab5_enriched.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[OK] Сохранено в JSON: {filename}")


def save_report(report: dict, filename: str = "segment_report.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"[OK] Отчёт по сегментам сохранён: {filename}")


def main():
    print("=" * 60)
    print("Лабораторная работа №5: Продвинутое обогащение данных")
    print("=" * 60)

    print("\n[1] NLP-анализ комментариев руководителей...")
    data = nlp_enrichment(EMPLOYEES)
    for e in data[:2]:
        print(f"   {e['fio']}: тональность={e['comment_sentiment']}, "
              f"ключевые слова={e['comment_keywords']}")

    print("\n[2] Обогащение навыками из внешнего API...")
    data = enrich_skills_from_api(data)
    for e in data[:2]:
        print(f"   {e['fio']}: навыки={e['skills']}")

    print("\n[3] Корректировка зарплаты по региональному коэффициенту...")
    data = enrich_regional_salary(data)
    for e in data[:2]:
        print(f"   {e['fio']}: коэффициент={e['region_coefficient']}, "
              f"зарплата с учётом региона={e['salary_regional_adjusted']}")

    print("\n[4] Сегментация сотрудников...")
    data = segment_employees(data)
    for e in data:
        print(f"   {e['fio']}: кластер={e['cluster']}")

    print("\n[5] Отчёт по сегментам...")
    report = generate_segment_report(data)
    print(json.dumps(report, ensure_ascii=False, indent=2))

    print("\n[6] Сохранение результатов...")
    save_enriched_csv(data, "employees_lab5_enriched.csv")
    save_enriched_json(data, "employees_lab5_enriched.json")
    save_report(report, "segment_report.json")


if __name__ == "__main__":
    main()