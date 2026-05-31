"""
Генератор звітів з метриками тестування
"""

from datetime import datetime
from loguru import logger
from .export import export_to_csv, export_to_markdown


class MetricsReporter:
    """
    Генератор звітів з метриками валідації медичних приладів

    Підтримує експорт в CSV, Markdown та текстовий формат
    """

    def __init__(self):
        """Ініціалізація репортера"""
        logger.info("MetricsReporter ініціалізовано")

    def generate_summary_table(self, results: list) -> str:
        """
        Створює текстову таблицю результатів

        Args:
            results: список результатів тестів

        Returns:
            str: форматована таблиця
        """
        if not results:
            return "Немає результатів для відображення"

        # Заголовок
        table = "\n" + "=" * 120 + "\n"
        table += f"{'№':<4} {'Сценарій':<30} {'ЧСС еталон':<12} {'ЧСС вимір':<12} {'Похибка %':<12} {'Sens %':<10} {'Prec %':<10} {'Результ':<8}\n"
        table += "=" * 120 + "\n"

        # Рядки
        for i, result in enumerate(results, 1):
            passed = "[OK]" if result['metrics']['sensitivity'] > 95 and result['metrics']['precision'] > 95 else "[FAIL]"
            table += f"{i:<4} {result.get('test_name', 'N/A')[:28]:<30} "
            table += f"{result['ground_truth']['hr']:<12.1f} "
            table += f"{result['detected']['hr']:<12.1f} "
            table += f"{result['metrics']['error_percent']:<12.2f} "
            table += f"{result['metrics']['sensitivity']:<10.2f} "
            table += f"{result['metrics']['precision']:<10.2f} "
            table += f"{passed:<8}\n"

        table += "=" * 120 + "\n"

        return table

    def print_summary(self, results: list):
        """
        Виводить зведену статистику в консоль

        Args:
            results: список результатів тестів
        """
        if not results:
            print("Немає результатів")
            return

        # Розрахунок статистики
        sensitivities = [r['metrics']['sensitivity'] for r in results]
        precisions = [r['metrics']['precision'] for r in results]
        hr_errors = [r['metrics']['error_percent'] for r in results]

        avg_sensitivity = sum(sensitivities) / len(sensitivities)
        avg_precision = sum(precisions) / len(precisions)
        avg_hr_error = sum(hr_errors) / len(hr_errors)
        max_hr_error = max(hr_errors)
        min_sensitivity = min(sensitivities)
        passed_tests = sum(1 for r in results if r['metrics']['sensitivity'] > 95 and r['metrics']['precision'] > 95)

        # Виведення
        print("\n" + "=" * 60)
        print("ЗВЕДЕНА СТАТИСТИКА ТЕСТУВАННЯ")
        print("=" * 60)
        print(f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        print(f"Всього тестів:        {len(results)}")
        print(f"Пройшли (>95%):       {passed_tests} ({passed_tests/len(results)*100:.1f}%)")
        print(f"\nСередня Sensitivity:  {avg_sensitivity:.2f}%")
        print(f"Мінімальна Sens:      {min_sensitivity:.2f}%")
        print(f"\nСередня Precision:    {avg_precision:.2f}%")
        print(f"\nСередня похибка ЧСС:  {avg_hr_error:.2f}%")
        print(f"Максимальна похибка:  {max_hr_error:.2f}%")
        print("=" * 60 + "\n")

        # Висновок
        if passed_tests == len(results):
            print("[OK] ВИСНОВОК: Прилад успішно пройшов всі тести!\n")
        elif passed_tests >= len(results) * 0.8:
            print("[WARNING] ВИСНОВОК: Прилад потребує калібрування в деяких сценаріях.\n")
        else:
            print("[FAIL] ВИСНОВОК: Прилад НЕ пройшов тестування.\n")

    def export_all(self, results: list, prefix: str = "test"):
        """
        Експортує результати в усі формати

        Args:
            results: список результатів
            prefix: префікс для назв файлів

        Returns:
            dict: шляхи до створених файлів
        """
        csv_file = export_to_csv(results, f"{prefix}_results.csv")
        md_file = export_to_markdown(results, f"{prefix}_report.md")

        return {
            'csv': csv_file,
            'markdown': md_file
        }


if __name__ == "__main__":
    # Тест репортера
    print("=== Тест MetricsReporter ===\n")

    # Створюємо тестові дані
    test_results = [
        {
            'test_name': 'Спокій',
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
        },
        {
            'test_name': 'Біг',
            'test_params': {'heart_rate': 150, 'duration': 60, 'hrv': 0.03, 'snr_db': None},
            'ground_truth': {'hr': 150.0, 'num_peaks': 150},
            'detected': {'hr': 149.2, 'num_peaks': 149},
            'metrics': {
                'error_bpm': 0.8,
                'error_percent': 0.53,
                'tp': 148,
                'fp': 1,
                'fn': 2,
                'sensitivity': 98.67,
                'precision': 99.33,
                'f1_score': 99.00
            }
        }
    ]

    reporter = MetricsReporter()

    # Таблиця
    print(reporter.generate_summary_table(test_results))

    # Статистика
    reporter.print_summary(test_results)

    print("=" * 60)
