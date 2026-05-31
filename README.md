"""
Експорт результатів у різні формати (CSV, Markdown)
"""

import csv
from datetime import datetime
from loguru import logger


def export_to_csv(results: list, output_file: str = 'results.csv'):
    """
    Експорт результатів тестування в CSV файл

    Args:
        results: список результатів тестів
        output_file: шлях до вихідного файлу

    Returns:
        str: шлях до створеного файлу
    """
    if not results:
        logger.warning("Немає результатів для експорту")
        return None

    # Заголовки таблиці
    headers = [
        'Сценарій',
        'ЧСС еталонна (уд/хв)',
        'ЧСС виміряна (уд/хв)',
        'Похибка ЧСС (%)',
        'Похибка ЧСС (уд/хв)',
        'Кількість піків (еталон)',
        'Кількість піків (вимір)',
        'True Positives',
        'False Positives',
        'False Negatives',
        'Sensitivity (%)',
        'Precision (%)',
        'F1-score',
        'SNR (дБ)',
        'HRV (%)',
        'Тривалість (с)'
    ]

    # Підготовка даних
    rows = []
    for result in results:
        row = [
            result.get('test_name', 'N/A'),
            f"{result['ground_truth']['hr']:.2f}",
            f"{result['detected']['hr']:.2f}",
            f"{result['metrics']['error_percent']:.2f}",
            f"{result['metrics']['error_bpm']:.2f}",
            result['ground_truth']['num_peaks'],
            result['detected']['num_peaks'],
            result['metrics']['tp'],
            result['metrics']['fp'],
            result['metrics']['fn'],
            f"{result['metrics']['sensitivity']:.2f}",
            f"{result['metrics']['precision']:.2f}",
            f"{result['metrics']['f1_score']:.2f}",
            result['test_params']['snr_db'] if result['test_params']['snr_db'] else '-',
            f"{result['test_params']['hrv']*100:.1f}",
            result['test_params']['duration']
        ]
        rows.append(row)

    # Запис у файл
    with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    logger.info(f"Результати експортовано в CSV: {output_file}")
    return output_file


def export_to_markdown(results: list, output_file: str = 'report.md', include_details: bool = True):
    """
    Експорт результатів у Markdown звіт

    Args:
        results: список результатів тестів
        output_file: шлях до вихідного файлу
        include_details: включити детальний опис кожного тесту

    Returns:
        str: шлях до створеного файлу
    """
    if not results:
        logger.warning("Немає результатів для експорту")
        return None

    # Розрахунок зведеної статистики
    sensitivities = [r['metrics']['sensitivity'] for r in results]
    precisions = [r['metrics']['precision'] for r in results]
    hr_errors = [r['metrics']['error_percent'] for r in results]

    avg_sensitivity = sum(sensitivities) / len(sensitivities)
    avg_precision = sum(precisions) / len(precisions)
    avg_hr_error = sum(hr_errors) / len(hr_errors)
    passed_tests = sum(1 for r in results if r['metrics']['sensitivity'] > 95 and r['metrics']['precision'] > 95)

    # Формування звіту
    report = f"""# Звіт Тестування Медичного Приладу

**Дата тестування:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Зведена Статистика

- **Всього тестів:** {len(results)}
- **Пройшли тест (>95%):** {passed_tests} ({passed_tests/len(results)*100:.1f}%)
- **Середня Sensitivity:** {avg_sensitivity:.2f}%
- **Середня Precision:** {avg_precision:.2f}%
- **Середня похибка ЧСС:** {avg_hr_error:.2f}%

---

## Таблиця Результатів

| № | Сценарій | ЧСС еталон | ЧСС вимір | Похибка (%) | Sensitivity (%) | Precision (%) | Результат |
|---|----------|------------|-----------|-------------|-----------------|---------------|-----------|
"""

    # Додавання рядків таблиці
    for i, result in enumerate(results, 1):
        passed = "✅" if result['metrics']['sensitivity'] > 95 and result['metrics']['precision'] > 95 else "❌"
        report += f"| {i} | {result.get('test_name', 'N/A')} | "
        report += f"{result['ground_truth']['hr']:.1f} | "
        report += f"{result['detected']['hr']:.1f} | "
        report += f"{result['metrics']['error_percent']:.2f} | "
        report += f"{result['metrics']['sensitivity']:.2f} | "
        report += f"{result['metrics']['precision']:.2f} | "
        report += f"{passed} |\n"

    # Детальний опис кожного тесту
    if include_details:
        report += "\n---\n\n## Детальні Результати\n\n"

        for i, result in enumerate(results, 1):
            metrics = result['metrics']
            params = result['test_params']
            gt = result['ground_truth']
            det = result['detected']

            report += f"""### {i}. {result.get('test_name', 'Тест ' + str(i))}

**Параметри тесту:**
- ЧСС: {params['heart_rate']} уд/хв
- Тривалість: {params['duration']} с
- HRV: {params['hrv']*100:.1f}%
- SNR: {params['snr_db'] if params['snr_db'] else 'Без шуму'}

**Результати:**
- ✅ Еталонна ЧСС: {gt['hr']:.1f} уд/хв ({gt['num_peaks']} піків)
- 📊 Виміряна ЧСС: {det['hr']:.1f} уд/хв ({det['num_peaks']} піків)
- 📉 Похибка: {metrics['error_bpm']:.2f} уд/хв ({metrics['error_percent']:.2f}%)

**Якість детекції:**
- TP (правильно знайдені): {metrics['tp']}
- FP (помилкові): {metrics['fp']}
- FN (пропущені): {metrics['fn']}
- **Sensitivity:** {metrics['sensitivity']:.2f}%
- **Precision:** {metrics['precision']:.2f}%
- **F1-score:** {metrics['f1_score']:.3f}

**Висновок:** {"✅ Прилад ПРОЙШОВ тест" if metrics['sensitivity'] > 95 and metrics['precision'] > 95 else "❌ Прилад НЕ ПРОЙШОВ тест"}

---

"""

    # Фінальний висновок
    report += f"""## Загальний Висновок

"""

    if passed_tests == len(results):
        report += f"""✅ **Прилад успішно пройшов всі {len(results)} тести.**

Рекомендація: Прилад придатний для клінічного використання.
"""
    elif passed_tests >= len(results) * 0.8:
        report += f"""⚠️ **Прилад пройшов {passed_tests} з {len(results)} тестів ({passed_tests/len(results)*100:.1f}%).**

Рекомендація: Потрібна додаткова калібрування в сценаріях, що не пройшли тест.
"""
    else:
        report += f"""❌ **Прилад НЕ пройшов тестування** - тільки {passed_tests} з {len(results)} тестів ({passed_tests/len(results)*100:.1f}%).**

Рекомендація: Необхідна повна ревізія алгоритмів детекції або апаратної частини.
"""

    report += f"""
---

**Звіт згенеровано:** HeartBeat Medical Device Validator v1.0
"""

    # Запис у файл
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)

    logger.info(f"Markdown звіт створено: {output_file}")
    return output_file


if __name__ == "__main__":
    # Тест експорту
    print("=== Тест Експорту ===\n")

    # Створюємо тестові результати
    test_results = [
        {
            'test_name': 'Тест 1 - Спокій',
            'test_params': {'heart_rate': 70, 'duration': 60, 'hrv': 0.05, 'snr_db': None},
            'ground_truth': {'hr': 70.0, 'num_peaks': 70},
            'detected': {'hr': 69.8, 'num_peaks': 70},
            'metrics': {
                'error_bpm': 0.2,
                'error_percent': 0.29,
                'tp': 69,
                'fp': 1,
                'fn': 1,
                'sensitivity': 98.57,
                'precision': 98.57,
                'f1_score': 98.57
            }
        }
    ]

    # Експорт в CSV
    csv_file = export_to_csv(test_results, 'test_results.csv')
    print(f"CSV створено: {csv_file}\n")

    # Експорт в Markdown
    md_file = export_to_markdown(test_results, 'test_report.md')
    print(f"Markdown створено: {md_file}\n")

    print("=" * 50)
