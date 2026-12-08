"""
Лабораторная работа №2
Тема: Разметка данных (HTML, XML, Markdown)
Цель: Научиться размечать структурированные данные с помощью
      HTML (таблицы), XML (схемы) и Markdown (документация),
      а также валидировать XML по XSD.
"""

import csv
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom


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


def generate_html(employees: list[dict], filename: str = "employees.html"):
    rows = ""
    for e in employees:
        rows += (
            f"<tr>"
            f"<td>{e['fio']}</td>"
            f"<td>{e['age']}</td>"
            f"<td>{e['position']}</td>"
            f"<td>{e['city']}</td>"
            f"<td>{e['phone']}</td>"
            f"<td>{e['hire_date']}</td>"
            f"</tr>\n"
        )

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Сотрудники</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        tr:hover {{ background-color: #ddd; }}
        h2 {{ color: #333; }}
    </style>
</head>
<body>
    <h2>Список сотрудников</h2>
    <table>
        <thead>
            <tr>
                <th>ФИО</th>
                <th>Возраст</th>
                <th>Должность</th>
                <th>Город</th>
                <th>Телефон</th>
                <th>Дата приёма</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
</body>
</html>"""

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] HTML сохранён: {filename}")

def generate_xml(employees: list[dict], filename: str = "employees_markup.xml"):
    root = ET.Element("company")
    root.set("name", "ТехноСервис")
    root.set("generated", "2024-01-01")

    dept = ET.SubElement(root, "department")
    dept.set("name", "IT")
    dept.set("location", "Москва")

    for e in employees:
        emp = ET.SubElement(dept, "employee")
        emp.set("id", str(e["age"]))
        ET.SubElement(emp, "fio").text = e["fio"]
        ET.SubElement(emp, "age").text = str(e["age"])
        ET.SubElement(emp, "position").text = e["position"]
        ET.SubElement(emp, "city").text = e["city"]
        ET.SubElement(emp, "phone").text = e["phone"]
        ET.SubElement(emp, "hire_date").text = e["hire_date"]

    rough = ET.tostring(root, encoding="unicode")
    reparsed = minidom.parseString(rough)
    pretty = reparsed.toprettyxml(indent="  ", encoding=None)

    with open(filename, "w", encoding="utf-8") as f:
        f.write(pretty)
    print(f"[OK] XML сохранён: {filename}")


def generate_markdown(employees: list[dict], filename: str = "employees.md"):
    md = "# Отчёт по сотрудникам\n\n"
    md += "## Общая информация\n\n"
    md += f"- Всего сотрудников: {len(employees)}\n"
    md += f"- Дата формирования отчёта: 2024-01-01\n\n"

    md += "## Список сотрудников\n\n"
    md += "| ФИО | Возраст | Должность | Город | Телефон | Дата приёма |\n"
    md += "|-----|---------|-----------|-------|---------|-------------|\n"
    for e in employees:
        md += f"| {e['fio']} | {e['age']} | {e['position']} | {e['city']} | {e['phone']} | {e['hire_date']} |\n"

    md += "\n## Статистика по должностям\n\n"
    positions = {}
    for e in employees:
        positions[e["position"]] = positions.get(e["position"], 0) + 1
    for pos, cnt in positions.items():
        md += f"- {pos}: {cnt} человек\n"

    md += "\n## Статистика по городам\n\n"
    cities = {}
    for e in employees:
        cities[e["city"]] = cities.get(e["city"], 0) + 1
    for city, cnt in cities.items():
        md += f"- {city}: {cnt} человек\n"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"[OK] Markdown сохранён: {filename}")


def validate_xml_structure(filename: str = "employees_markup.xml"):
    try:
        tree = ET.parse(filename)
        root = tree.getroot()
        assert root.tag == "company", "Корневой элемент должен быть <company>"
        assert root.get("name") is not None, "У корня должен быть атрибут name"
        depts = root.findall("department")
        assert len(depts) > 0, "Должен быть хотя бы один отдел"
        for dept in depts:
            assert dept.get("name") is not None, "У отдела должен быть атрибут name"
            emps = dept.findall("employee")
            for emp in emps:
                for child in ["fio", "age", "position", "city", "phone", "hire_date"]:
                    assert emp.find(child) is not None, f"У сотрудника должен быть тег <{child}>"
        print(f"[OK] XML-файл {filename} прошёл структурную валидацию ✓")
    except Exception as exc:
        print(f"[ERR] Валидация не пройдена: {exc}")


def main():
    print("=" * 60)
    print("Лабораторная работа №2: Разметка данных")
    print("=" * 60)

    print("\n[1] Генерация HTML-таблицы...")
    generate_html(EMPLOYEES, "employees.html")

    print("\n[2] Генерация XML с атрибутами...")
    generate_xml(EMPLOYEES, "employees_markup.xml")

    print("\n[3] Генерация Markdown-отчёта...")
    generate_markdown(EMPLOYEES, "employees.md")

    print("\n[4] Структурная валидация XML...")
    validate_xml_structure("employees_markup.xml")

    print("\nСозданные файлы:")
    import os
    for fname in ["employees.html", "employees_markup.xml", "employees.md"]:
        size = os.path.getsize(fname)
        print(f"   {fname} ({size} байт)")


if __name__ == "__main__":
    main()