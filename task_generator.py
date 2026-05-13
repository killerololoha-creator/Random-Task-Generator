import json
import os
import random
from collections import deque
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Optional

# ==================== МОДЕЛИ (Models) ====================

class Task(ABC):
    """Абстрактный базовый класс задачи"""

    def __init__(self, description: str, difficulty: str):
        self._description = description
        self._difficulty = difficulty
        self._created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        if not value or not value.strip():
            raise ValueError("Описание задачи не может быть пустым")
        self._description = value.strip()

    @property
    def difficulty(self) -> str:
        return self._difficulty

    @difficulty.setter
    def difficulty(self, value: str):
        valid_difficulties = ["Легкая", "Средняя", "Сложная"]
        if value not in valid_difficulties:
            raise ValueError(f"Сложность должна быть одной из: {valid_difficulties}")
        self._difficulty = value

    @property
    def created_at(self) -> str:
        return self._created_at

    @property
    @abstractmethod
    def type(self) -> str:
        """Тип задачи (абстрактный метод)"""
        pass

    def to_dict(self) -> dict:
        """Преобразование в словарь для JSON"""
        return {
            "type": self.type,
            "description": self.description,
            "difficulty": self.difficulty,
            "created_at": self.created_at
        }

    def __str__(self) -> str:
        return f"[{self.type}] {self.description} (Сложность: {self.difficulty})"


# Конкретные классы задач (наследование)
class WorkTask(Task):
    """Рабочая задача"""

    @property
    def type(self) -> str:
        return "Работа"

    def __str__(self) -> str:
        return f"💼 {super().__str__()}"


class SportTask(Task):
    """Спортивная задача"""

    @property
    def type(self) -> str:
        return "Спорт"

    def __str__(self) -> str:
        return f"🏃 {super().__str__()}"


class StudyTask(Task):
    """Учебная задача"""

    @property
    def type(self) -> str:
        return "Учеба"

    def __str__(self) -> str:
        return f"📚 {super().__str__()}"


class HomeTask(Task):
    """Домашняя задача"""

    @property
    def type(self) -> str:
        return "Дом"

    def __str__(self) -> str:
        return f"🏠 {super().__str__()}"


class CreativeTask(Task):
    """Творческая задача"""

    @property
    def type(self) -> str:
        return "Творчество"

    def __str__(self) -> str:
        return f"🎨 {super().__str__()}"


# ==================== ФАБРИКА (Factory Pattern) ====================

class TaskFactory:
    """Фабрика для создания задач разных типов"""

    # Предопределенные описания задач
    TASKS_DB = {
        "Работа": [
            "Завершить отчет по проекту",
            "Провести совещание с командой",
            "Подготовить презентацию для клиента",
            "Оптимизировать рабочий процесс",
            "Изучить новую технологию",
            "Написать документацию",
            "Разобрать рабочую почту",
            "Составить план на неделю"
        ],
        "Спорт": [
            "Сделать утреннюю зарядку",
            "Пробежать 5 км",
            "Сходить в спортзал",
            "Покататься на велосипеде",
            "Поплавать в бассейне",
            "Сделать растяжку",
            "Поиграть в теннис",
            "Пойти на йогу"
        ],
        "Учеба": [
            "Прочитать главу из книги",
            "Выучить новые слова",
            "Решить задачи по математике",
            "Посмотреть обучающий курс",
            "Написать конспект",
            "Подготовиться к экзамену",
            "Изучить новую тему",
            "Сделать домашнее задание"
        ],
        "Дом": [
            "Убраться в комнате",
            "Приготовить ужин",
            "Полить цветы",
            "Сходить в магазин",
            "Постирать белье",
            "Помыть посуду",
            "Вынести мусор",
            "Организовать хранение вещей"
        ],
        "Творчество": [
            "Нарисовать картину",
            "Написать стихотворение",
            "Сделать поделку",
            "Сыграть на музыкальном инструменте",
            "Сфотографировать природу",
            "Создать видеоролик",
            "Написать рассказ",
            "Сделать скетчинг"
        ]
    }

    @staticmethod
    def create_task(task_type: str, description: str = None, difficulty: str = "Средняя") -> Task:
        """Создание задачи определенного типа"""
        task_classes = {
            "Работа": WorkTask,
            "Спорт": SportTask,
            "Учеба": StudyTask,
            "Дом": HomeTask,
            "Творчество": CreativeTask
        }

        if task_type not in task_classes:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

        # Если описание не предоставлено, берем из базы
        if not description:
            descriptions = TaskFactory.TASKS_DB.get(task_type, ["Выполнить задачу"])
            description = random.choice(descriptions)

        return task_classes[task_type](description, difficulty)

    @staticmethod
    def generate_random_task() -> Task:
        """Генерация случайной задачи"""
        task_types = list(TaskFactory.TASKS_DB.keys())
        random_type = random.choice(task_types)
        difficulties = ["Легкая", "Средняя", "Сложная"]
        random_difficulty = random.choice(difficulties)

        return TaskFactory.create_task(random_type, None, random_difficulty)

    @staticmethod
    def get_task_types() -> List[str]:
        """Получение списка доступных типов задач"""
        return list(TaskFactory.TASKS_DB.keys())


# ==================== МЕНЕДЖЕР ЗАДАЧ (Controller) ====================

class TaskManager:
    """Менеджер для управления задачами"""

    def __init__(self, history_file: str = "tasks_history.json"):
        self.history_file = history_file
        self.history: deque = deque(maxlen=50)  # Очередь из 50 последних задач
        self.custom_tasks: List[Task] = []
        self.load_history()

    def generate_task(self, task_type: str = None) -> Task:
        """Генерация новой задачи"""
        if task_type:
            task = TaskFactory.create_task(task_type)
        else:
            task = TaskFactory.generate_random_task()

        self.history.append(task)
        self.save_history()
        return task

    def add_custom_task(self, task_type: str, description: str, difficulty: str) -> Task:
        """Добавление пользовательской задачи"""
        task = TaskFactory.create_task(task_type, description, difficulty)
        self.custom_tasks.append(task)
        return task

    def filter_tasks_by_type(self, task_type: str) -> List[Task]:
        """Фильтрация задач по типу"""
        all_tasks = list(self.history) + self.custom_tasks
        return [task for task in all_tasks if task.type == task_type]

    def filter_tasks_by_difficulty(self, difficulty: str) -> List[Task]:
        """Фильтрация задач по сложности"""
        all_tasks = list(self.history) + self.custom_tasks
        return [task for task in all_tasks if task.difficulty == difficulty]

    def get_history(self) -> List[Task]:
        """Получение истории задач"""
        return list(self.history)

    def get_statistics(self) -> dict:
        """Получение статистики по задачам"""
        all_tasks = list(self.history) + self.custom_tasks

        if not all_tasks:
            return {"total": 0}

        stats = {
            "total": len(all_tasks),
            "by_type": {},
            "by_difficulty": {}
        }

        for task in all_tasks:
            # По типам
            stats["by_type"][task.type] = stats["by_type"].get(task.type, 0) + 1
            # По сложности
            stats["by_difficulty"][task.difficulty] = stats["by_difficulty"].get(task.difficulty, 0) + 1

        return stats

    def clear_history(self):
        """Очистка истории"""
        self.history.clear()
        self.save_history()

    def save_history(self):
        """Сохранение истории в JSON"""
        try:
            data = {
                "history": [task.to_dict() for task in self.history],
                "custom_tasks": [task.to_dict() for task in self.custom_tasks],
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения: {e}")

    def load_history(self):
        """Загрузка истории из JSON"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                    # Загрузка истории
                    self.history.clear()
                    for task_data in data.get("history", []):
                        task = TaskFactory.create_task(
                            task_data["type"],
                            task_data["description"],
                            task_data["difficulty"]
                        )
                        task._created_at = task_data["created_at"]
                        self.history.append(task)

                    # Загрузка пользовательских задач
                    self.custom_tasks.clear()
                    for task_data in data.get("custom_tasks", []):
                        task = TaskFactory.create_task(
                            task_data["type"],
                            task_data["description"],
                            task_data["difficulty"]
                        )
                        task._created_at = task_data["created_at"]
                        self.custom_tasks.append(task)

            except Exception as e:
                print(f"Ошибка загрузки: {e}")


# ==================== ПРЕДСТАВЛЕНИЕ (View) ====================

class ConsoleView:
    """Класс для консольного интерфейса"""

    @staticmethod
    def clear_screen():
        """Очистка экрана"""
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def show_main_menu():
        """Отображение главного меню"""
        ConsoleView.clear_screen()
        print("╔══════════════════════════════════════════════════════════╗")
        print("║         RANDOM TASK GENERATOR v1.0                      ║")
        print("╠══════════════════════════════════════════════════════════╣")
        print("║  1. 🎲 Сгенерировать случайную задачу                   ║")
        print("║  2. 📝 Сгенерировать задачу по типу                     ║")
        print("║  3. ➕ Добавить свою задачу                              ║")
        print("║  4. 📋 Показать историю задач                           ║")
        print("║  5. 🔍 Фильтрация задач                                  ║")
        print("║  6. 📊 Статистика                                       ║")
        print("║  7. 🗑️ Очистить историю                                 ║")
        print("║  8. 🚪 Выход                                            ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print()

    @staticmethod
    def show_filter_menu():
        """Отображение меню фильтрации"""
        ConsoleView.clear_screen()
        print("╔══════════════════════════════════════════════════════════╗")
        print("║                    ФИЛЬТРАЦИЯ ЗАДАЧ                     ║")
        print("╠══════════════════════════════════════════════════════════╣")
        print("║  1. По типу задачи                                      ║")
        print("║  2. По сложности                                        ║")
        print("║  3. Назад                                               ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print()

    @staticmethod
    def show_tasks(tasks: List[Task], title: str = "СПИСОК ЗАДАЧ"):
        """Отображение списка задач"""
        ConsoleView.clear_screen()
        print(f"╔══════════════════════════════════════════════════════════╗")
        print(f"║{title:^54}║")
        print(f"╚══════════════════════════════════════════════════════════╝")
        print()

        if not tasks:
            print("📭 Задач не найдено")
        else:
            for i, task in enumerate(tasks, 1):
                print(f"{i}. {task}")
                print(f"   📅 Создана: {task.created_at}")
                print("-" * 54)

        print(f"\n📊 Всего задач: {len(tasks)}")
        input("\nНажмите Enter для продолжения...")

    @staticmethod
    def get_input(prompt: str, allow_empty: bool = False) -> str:
        """Получение ввода от пользователя"""
        while True:
            value = input(prompt).strip()
            if value or allow_empty:
                return value
            ConsoleView.show_error("Поле не может быть пустым!")

    @staticmethod
    def get_choice(prompt: str, options: List[str]) -> str:
        """Получение выбора из списка опций"""
        while True:
            choice = ConsoleView.get_input(prompt)
            if choice in options:
                return choice
            ConsoleView.show_error(f"Выберите из вариантов: {', '.join(options)}")

    @staticmethod
    def get_task_type(task_types: List[str]) -> str:
        """Получение типа задачи от пользователя"""
        print("\n📋 Доступные типы задач:")
        for i, task_type in enumerate(task_types, 1):
            print(f"  {i}. {task_type}")

        while True:
            choice = ConsoleView.get_input("\nВыберите тип задачи (1-5): ")
            if choice.isdigit() and 1 <= int(choice) <= len(task_types):
                return task_types[int(choice) - 1]
            ConsoleView.show_error(f"Выберите число от 1 до {len(task_types)}")

    @staticmethod
    def get_difficulty() -> str:
        """Получение сложности задачи"""
        print("\n⭐ Сложность задачи:")
        print("  1. Легкая")
        print("  2. Средняя")
        print("  3. Сложная")

        difficulties = {"1": "Легкая", "2": "Средняя", "3": "Сложная"}

        while True:
            choice = ConsoleView.get_input("Выберите сложность (1-3): ")
            if choice in difficulties:
                return difficulties[choice]
            ConsoleView.show_error("Выберите 1, 2 или 3")

    @staticmethod
    def show_message(message: str, is_error: bool = False):
        """Отображение сообщения"""
        if is_error:
            print(f"\n❌ ОШИБКА: {message}")
        else:
            print(f"\n✅ {message}")
        input("\nНажмите Enter для продолжения...")

    @staticmethod
    def show_error(message: str):
        """Отображение ошибки"""
        print(f"\n❌ ОШИБКА: {message}")

    @staticmethod
    def show_success(message: str):
        """Отображение успеха"""
        print(f"\n✅ {message}")

    @staticmethod
    def show_statistics(stats: dict):
        """Отображение статистики"""
        ConsoleView.clear_screen()
        print("╔══════════════════════════════════════════════════════════╗")
        print("║                    СТАТИСТИКА ЗАДАЧ                     ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print()

        if stats["total"] == 0:
            print("📊 Нет данных для статистики")
        else:
            print(f"📊 Всего задач: {stats['total']}")
            print(f"\n📂 По типам:")
            for task_type, count in stats["by_type"].items():
                percent = (count / stats["total"]) * 100
                print(f"  • {task_type}: {count} ({percent:.1f}%)")

            print(f"\n⭐ По сложности:")
            for difficulty, count in stats["by_difficulty"].items():
                percent = (count / stats["total"]) * 100
                print(f"  • {difficulty}: {count} ({percent:.1f}%)")

        input("\nНажмите Enter для продолжения...")


# ==================== ГЛАВНОЕ ПРИЛОЖЕНИЕ ====================

class TaskGeneratorApp:
    """Главный класс приложения"""

    def __init__(self):
        self.manager = TaskManager()
        self.view = ConsoleView()

    def run(self):
        """Запуск приложения"""
        while True:
            self.view.show_main_menu()
            choice = self.view.get_input("Выберите опцию (1-8): ", allow_empty=True)

            if choice == "1":
                self.generate_random_task()
            elif choice == "2":
                self.generate_task_by_type()
            elif choice == "3":
                self.add_custom_task()
            elif choice == "4":
                self.show_history()
            elif choice == "5":
                self.filter_tasks_menu()
            elif choice == "6":
                self.show_statistics()
            elif choice == "7":
                self.clear_history()
            elif choice == "8":
                self.view.show_message("👋 До свидания!")
                break
            else:
                self.view.show_error("Неверный выбор! Попробуйте снова (1-8)")

    def generate_random_task(self):
        """Генерация случайной задачи"""
        task = self.manager.generate_task()
        self.view.clear_screen()
        print("╔══════════════════════════════════════════════════════════╗")
        print("║                 СГЕНЕРИРОВАННАЯ ЗАДАЧА                  ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print()
        print(f"🎲 {task}")
        print(f"📅 Создана: {task.created_at}")
        self.view.show_message("\n✨ Задача добавлена в историю!")

    def generate_task_by_type(self):
        """Генерация задачи по типу"""
        task_types = TaskFactory.get_task_types()
        task_type = self.view.get_task_type(task_types)
        task = self.manager.generate_task(task_type)

        self.view.clear_screen()
        print("╔══════════════════════════════════════════════════════════╗")
        print("║                 СГЕНЕРИРОВАННАЯ ЗАДАЧА                  ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print()
        print(f"🎲 {task}")
        print(f"📅 Создана: {task.created_at}")
        self.view.show_message("\n✨ Задача добавлена в историю!")

    def add_custom_task(self):
        """Добавление пользовательской задачи"""
        try:
            self.view.clear_screen()
            print("╔══════════════════════════════════════════════════════════╗")
            print("║               ДОБАВЛЕНИЕ СВОЕЙ ЗАДАЧИ                   ║")
            print("╚══════════════════════════════════════════════════════════╝")
            print()

            # Выбор типа задачи
            task_types = TaskFactory.get_task_types()
            task_type = self.view.get_task_type(task_types)

            # Ввод описания
            print()
            description = self.view.get_input("📝 Введите описание задачи: ")

            # Проверка длины описания (граничный тест)
            if len(description) < 3:
                self.view.show_error("Описание слишком короткое (минимум 3 символа)")
                return
            if len(description) > 200:
                if not input("Описание очень длинное (>200 символов). Продолжить? (y/n): ").lower() == 'y':
                    return

            # Выбор сложности
            difficulty = self.view.get_difficulty()

            # Создание задачи
            task = self.manager.add_custom_task(task_type, description, difficulty)
            self.manager.save_history()

            self.view.show_success(f"Задача добавлена!\n{task}")

        except ValueError as e:
            self.view.show_error(str(e))
        except Exception as e:
            self.view.show_error(f"Ошибка: {e}")

    def show_history(self):
        """Показать историю задач"""
        history = self.manager.get_history()
        if not history:
            self.view.show_error("История пуста. Сначала сгенерируйте несколько задач!")
            return

        self.view.show_tasks(history, "ИСТОРИЯ ЗАДАЧ")

    def filter_tasks_menu(self):
        """Меню фильтрации задач"""
        while True:
            self.view.show_filter_menu()
            choice = self.view.get_input("Выберите опцию (1-3): ", allow_empty=True)

            if choice == "1":
                self.filter_by_type()
                break
            elif choice == "2":
                self.filter_by_difficulty()
                break
            elif choice == "3":
                break
            else:
                self.view.show_error("Неверный выбор!")

    def filter_by_type(self):
        """Фильтрация по типу"""
        task_types = TaskFactory.get_task_types()
        task_type = self.view.get_task_type(task_types)

        filtered = self.manager.filter_tasks_by_type(task_type)

        if not filtered:
            self.view.show_error(f"Задач типа '{task_type}' не найдено")
        else:
            self.view.show_tasks(filtered, f"ЗАДАЧИ ТИПА: {task_type}")

    def filter_by_difficulty(self):
        """Фильтрация по сложности"""
        difficulty = self.view.get_difficulty()

        filtered = self.manager.filter_tasks_by_difficulty(difficulty)

        if not filtered:
            self.view.show_error(f"Задач сложности '{difficulty}' не найдено")
        else:
            self.view.show_tasks(filtered, f"ЗАДАЧИ СЛОЖНОСТИ: {difficulty}")

    def show_statistics(self):
        """Показать статистику"""
        stats = self.manager.get_statistics()
        self.view.show_statistics(stats)

    def clear_history(self):
        """Очистка истории"""
        if not self.manager.get_history():
            self.view.show_error("История уже пуста!")
            return

        confirm = input("\n⚠️ Вы уверены, что хотите очистить всю историю? (y/n): ").lower()
        if confirm == 'y':
            self.manager.clear_history()
            self.view.show_success("История очищена!")
        else:
            self.view.show_message("Операция отменена")


# ==================== ЗАПУСК ПРИЛОЖЕНИЯ ====================

def main():
    """Точка входа в приложение"""
    try:
        app = TaskGeneratorApp()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 До свидания!")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")


if __name__ == "__main__":
    main()
