"""
Лабораторная работа №1
Тема: Структурирование данных (CSV, JSON, XML)
Цель: Научиться структурировать неструктурированные данные,
      приводить их к табличному и иерархическому виду,
      сохранять в форматах CSV, JSON, XML.
"""

import csv
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
import os


RAW_DATA = """
Иванов Иван Иванович, 35, программист, Москва, +7-900-123-45-67, 2018-05-12
Петрова Мария Сергеевна, 28, аналитик, Санкт-Петербург, +7-905-987-65-43, 2020-03-20
Сидоров Алексей Дмитриевич, 42, менеджер, Екатеринбург, +7-910-555-00-11, 2015-11-03
Кузнецова Елена Васильевна, 31, дизайнер, Новосибирск, +7-920-111-22-33, 2019-07-15
Попов Дмитрий Андреевич, 29, программист, Казань, +7-930-444-55-66, 2021-01-10
"""


def parse_raw_data(raw_text: str) -> list[dict]:
    records = []
    for line in raw_text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 6:
            raise ValueError(f"Неверное количество полей в строке: {line}")
        fio, age, position, city, phone, hire_date = parts
        records.append({
            "fio": fio,
            "age": int(age),
            "position": position,
            "city": city,
            "phone": phone,
            "hire_date": hire_date,
        })
    return records


def save_to_csv(records: list[dict], filename: str = "employees.csv"):
    fieldnames = ["fio", "age", "position", "city", "phone", "hire_date"]
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    print(f"[OK] Сохранено в CSV: {filename}")


def save_to_json(records: list[dict], filename: str = "employees.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print(f"[OK] Сохранено в JSON: {filename}")


def save_to_xml(records: list[dict], filename: str = "employees.xml"):
    root = ET.Element("employees")
    for rec in records:
        emp = ET.SubElement(root, "employee")
        ET.SubElement(emp, "fio").text = rec["fio"]
        ET.SubElement(emp, "age").text = str(rec["age"])
        ET.SubElement(emp, "position").text = rec["position"]
        ET.SubElement(emp, "city").text = rec["city"]
        ET.SubElement(emp, "phone").text = rec["phone"]
        ET.SubElement(emp, "hire_date").text = rec["hire_date"]

    rough_string = ET.tostring(root, encoding="unicode")
    reparsed = minidom.parseString(rough_string)
    pretty = reparsed.toprettyxml(indent="  ", encoding=None)

    with open(filename, "w", encoding="utf-8") as f:
        f.write(pretty)
    print(f"[OK] Сохранено в XML: {filename}")


def load_csv(filename: str) -> list[dict]:
    with open(filename, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["age"] = int(row["age"])
    return rows


def load_json(filename: str) -> list[dict]:
    with open(filename, encoding="utf-8") as f:
        return json.load(f)


def load_xml(filename: str) -> list[dict]:
    tree = ET.parse(filename)
    root = tree.getroot()
    records = []
    for emp in root.findall("employee"):
        records.append({
            "fio": emp.find("fio").text,
            "age": int(emp.find("age").text),
            "position": emp.find("position").text,
            "city": emp.find("city").text,
            "phone": emp.find("phone").text,
            "hire_date": emp.find("hire_date").text,
        })
    return records


def main():
    print("=" * 60)
    print("Лабораторная работа №1: Структурирование данных")
    print("=" * 60)

    records = parse_raw_data(RAW_DATA)
    print(f"\n[1] Распознано записей: {len(records)}")
    for r in records:
        print("   ", r)

    save_to_csv(records, "employees.csv")
    save_to_json(records, "employees.json")
    save_to_xml(records, "employees.xml")

    print("\n[2] Проверка обратного чтения:")
    csv_data = load_csv("employees.csv")
    json_data = load_json("employees.json")
    xml_data = load_xml("employees.xml")

    print(f"   CSV:  {len(csv_data)} записей")
    print(f"   JSON: {len(json_data)} записей")
    print(f"   XML:  {len(xml_data)} записей")

    assert csv_data == records, "CSV данные не совпадают!"
    assert json_data == records, "JSON данные не совпадают!"
    assert xml_data == records, "XML данные не совпадают!"
    print("\n[3] Все форматы прошли проверку целостности ✓")

    print("\nСозданные файлы:")
    for fname in ["employees.csv", "employees.json", "employees.xml"]:
        size = os.path.getsize(fname)
        print(f"   {fname} ({size} байт)")


if __name__ == "__main__":
    main()