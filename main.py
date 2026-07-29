from datetime import datetime

from database import (
    add_task,
    clear_completed_tasks,
    complete_task,
    create_table,
    delete_task,
    get_statistics,
    get_task,
    get_tasks,
    restore_task,
    update_task,
)


PRIORITIES = {
    "1": "Низкий",
    "2": "Средний",
    "3": "Высокий",
}


def print_header(title: str) -> None:
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def pause() -> None:
    input("\nНажмите Enter, чтобы продолжить...")


def input_task_id() -> int | None:
    value = input("Введите ID задачи: ").strip()

    try:
        return int(value)
    except ValueError:
        print("Ошибка: ID должен быть целым числом.")
        return None


def input_priority(default: str = "Средний") -> str:
    print("\nВыберите приоритет:")
    print("1. Низкий")
    print("2. Средний")
    print("3. Высокий")

    value = input(f"Приоритет [{default}]: ").strip()

    if not value:
        return default

    priority = PRIORITIES.get(value)

    if priority is None:
        print("Такого варианта нет. Установлен средний приоритет.")
        return "Средний"

    return priority


def input_deadline(default: str | None = None) -> str | None:
    prompt = "Дедлайн в формате ДД.ММ.ГГГГ"

    if default:
        prompt += f" [{format_date(default)}]"

    value = input(f"{prompt}, или Enter без дедлайна: ").strip()

    if not value:
        return default

    try:
        parsed_date = datetime.strptime(value, "%d.%m.%Y")
        return parsed_date.strftime("%Y-%m-%d")
    except ValueError:
        print("Неверный формат даты. Дедлайн не изменён.")
        return default


def format_date(date_value: str | None) -> str:
    if not date_value:
        return "не указан"

    try:
        return datetime.strptime(date_value, "%Y-%m-%d").strftime("%d.%m.%Y")
    except ValueError:
        return date_value


def show_tasks(
    status: str | None = None,
    search_text: str | None = None,
) -> None:
    tasks = get_tasks(status=status, search_text=search_text)

    print_header("СПИСОК ЗАДАЧ")

    if not tasks:
        print("Задачи не найдены.")
        return

    for task in tasks:
        status_symbol = "✓" if task["is_completed"] else " "
        deadline = format_date(task["deadline"])

        print(f"\nID: {task['id']} [{status_symbol}] {task['title']}")
        print(f"Приоритет: {task['priority']}")
        print(f"Дедлайн: {deadline}")

        if task["description"]:
            print(f"Описание: {task['description']}")

        print("-" * 60)


def create_new_task() -> None:
    print_header("ДОБАВЛЕНИЕ ЗАДАЧИ")

    title = input("Название задачи: ").strip()

    if not title:
        print("Ошибка: название задачи не может быть пустым.")
        return

    description = input("Описание задачи: ").strip()
    priority = input_priority()
    deadline = input_deadline()

    task_id = add_task(
        title=title,
        description=description,
        priority=priority,
        deadline=deadline,
    )

    print(f"\nЗадача успешно добавлена. Её ID: {task_id}")


def mark_task_completed() -> None:
    print_header("ВЫПОЛНЕНИЕ ЗАДАЧИ")

    show_tasks(status="active")
    task_id = input_task_id()

    if task_id is None:
        return

    task = get_task(task_id)

    if task is None:
        print("Задача с таким ID не найдена.")
        return

    if task["is_completed"]:
        print("Эта задача уже выполнена.")
        return

    if complete_task(task_id):
        print("Задача отмечена выполненной.")


def return_task_to_active() -> None:
    print_header("ВОЗВРАТ ЗАДАЧИ")

    show_tasks(status="completed")
    task_id = input_task_id()

    if task_id is None:
        return

    task = get_task(task_id)

    if task is None:
        print("Задача с таким ID не найдена.")
        return

    if not task["is_completed"]:
        print("Эта задача уже активна.")
        return

    if restore_task(task_id):
        print("Задача возвращена в список активных.")


def edit_existing_task() -> None:
    print_header("РЕДАКТИРОВАНИЕ ЗАДАЧИ")

    show_tasks()
    task_id = input_task_id()

    if task_id is None:
        return

    task = get_task(task_id)

    if task is None:
        print("Задача с таким ID не найдена.")
        return

    print("\nОставьте поле пустым, чтобы сохранить старое значение.")

    title = input(f"Название [{task['title']}]: ").strip()
    title = title or task["title"]

    current_description = task["description"] or "нет"
    description = input(f"Описание [{current_description}]: ").strip()

    if not description:
        description = task["description"]

    priority = input_priority(default=task["priority"])
    deadline = input_deadline(default=task["deadline"])

    if update_task(
        task_id=task_id,
        title=title,
        description=description,
        priority=priority,
        deadline=deadline,
    ):
        print("Задача успешно изменена.")


def remove_task() -> None:
    print_header("УДАЛЕНИЕ ЗАДАЧИ")

    show_tasks()
    task_id = input_task_id()

    if task_id is None:
        return

    task = get_task(task_id)

    if task is None:
        print("Задача с таким ID не найдена.")
        return

    confirmation = input(
        f'Удалить задачу «{task["title"]}»? (да/нет): '
    ).strip().lower()

    if confirmation not in {"да", "д", "yes", "y"}:
        print("Удаление отменено.")
        return

    if delete_task(task_id):
        print("Задача удалена.")


def search_tasks() -> None:
    print_header("ПОИСК ЗАДАЧ")

    search_text = input("Введите текст для поиска: ").strip()

    if not search_text:
        print("Поисковая строка не может быть пустой.")
        return

    show_tasks(search_text=search_text)


def show_statistics() -> None:
    print_header("СТАТИСТИКА")

    statistics = get_statistics()

    print(f"Всего задач: {statistics['total']}")
    print(f"Активных: {statistics['active']}")
    print(f"Выполненных: {statistics['completed']}")

    if statistics["total"] > 0:
        percent = round(
            statistics["completed"] / statistics["total"] * 100
        )
        print(f"Процент выполнения: {percent}%")


def remove_completed_tasks() -> None:
    print_header("ОЧИСТКА ВЫПОЛНЕННЫХ ЗАДАЧ")

    confirmation = input(
        "Удалить все выполненные задачи? (да/нет): "
    ).strip().lower()

    if confirmation not in {"да", "д", "yes", "y"}:
        print("Очистка отменена.")
        return

    deleted_count = clear_completed_tasks()
    print(f"Удалено выполненных задач: {deleted_count}")


def print_menu() -> None:
    print_header("TASK MANAGER")

    print("1. Показать все задачи")
    print("2. Показать активные задачи")
    print("3. Показать выполненные задачи")
    print("4. Добавить задачу")
    print("5. Отметить задачу выполненной")
    print("6. Вернуть задачу в активные")
    print("7. Редактировать задачу")
    print("8. Удалить задачу")
    print("9. Найти задачу")
    print("10. Показать статистику")
    print("11. Удалить выполненные задачи")
    print("0. Выход")


def main() -> None:
    create_table()

    actions = {
        "1": lambda: show_tasks(),
        "2": lambda: show_tasks(status="active"),
        "3": lambda: show_tasks(status="completed"),
        "4": create_new_task,
        "5": mark_task_completed,
        "6": return_task_to_active,
        "7": edit_existing_task,
        "8": remove_task,
        "9": search_tasks,
        "10": show_statistics,
        "11": remove_completed_tasks,
    }

    while True:
        print_menu()
        choice = input("\nВыберите действие: ").strip()

        if choice == "0":
            print("\nРабота программы завершена.")
            break

        action = actions.get(choice)

        if action is None:
            print("\nТакого пункта меню нет.")
            pause()
            continue

        action()
        pause()


if __name__ == "__main__":
    main()