from datetime import datetime
from collections import deque
import copy


# здесь хранится одна задача со всеми её полями
class Task:
    # просто создаём задачу с четырьмя полями
    def __init__(self, name, priority, duration, deadline):
        self.name = name          # название задачи
        self.priority = priority  # строка: "низкий", "средний" или "высокий"
        self.duration = duration  # время выполнения в минутах
        self.deadline = deadline  # объект datetime.date

    # чтобы удобно печатать задачу в консоль
    def __str__(self):
        return (
            f"  Название:  {self.name}\n"
            f"  Приоритет: {self.priority}\n"
            f"  Время:     {self.duration} мин.\n"
            f"  Дедлайн:   {self.deadline.strftime('%d.%m.%Y')}"
        )


# стек для хранения истории действий
class Stack:
    # просто список, верхушка справа
    def __init__(self):
        self.items = []
        self.max_size = 10  # храним не больше 10 действий

    # кладём новое действие на верх стека
    def push(self, action):
        self.items.append(action)
        # если стек переполнен, выбрасываем самое старое действие снизу
        if len(self.items) > self.max_size:
            self.items.pop(0)

    # снимаем последнее действие чтобы откатить его
    def pop(self):
        if self.is_empty():
            return None
        return self.items.pop()

    # проверяем пустой ли стек
    def is_empty(self):
        return len(self.items) == 0


# очередь задач на исполнение, первый вошёл первый вышел
class Queue:
    # используем deque из collections, он быстрее списка для очереди
    def __init__(self):
        self.items = deque()

    # добавляем задачу в конец очереди
    def enqueue(self, task):
        self.items.append(task)

    # забираем задачу с начала очереди
    def dequeue(self):
        if self.is_empty():
            return None
        return self.items.popleft()

    # смотрим что первым стоит в очереди, не удаляя
    def peek(self):
        if self.is_empty():
            return None
        return self.items[0]

    def is_empty(self):
        return len(self.items) == 0

    # сколько задач ждёт в очереди
    def size(self):
        return len(self.items)


# один узел бинарного дерева поиска
class BSTNode:
    # каждый узел хранит задачу и ссылки на детей
    def __init__(self, task):
        self.task = task
        self.left = None   # сюда идут задачи с более ранним дедлайном
        self.right = None  # сюда идут задачи с более поздним дедлайном


# само бинарное дерево поиска по дедлайну
class BST:
    def __init__(self):
        self.root = None  # изначально дерево пустое

    # вставляем задачу в правильное место в дереве
    def insert(self, task):
        if self.root is None:
            # дерево пустое, задача становится корнем
            self.root = BSTNode(task)
        else:
            self._insert_recursive(self.root, task)

    # рекурсивно находим куда вставить задачу
    def _insert_recursive(self, node, task):
        if task.deadline <= node.task.deadline:
            # дедлайн раньше или такой же - идём влево
            if node.left is None:
                node.left = BSTNode(task)
            else:
                self._insert_recursive(node.left, task)
        else:
            # дедлайн позже - идём вправо
            if node.right is None:
                node.right = BSTNode(task)
            else:
                self._insert_recursive(node.right, task)

    # обходим дерево inorder: левое - корень - правое, получаем задачи по порядку дедлайна
    def inorder(self):
        result = []
        self._inorder_recursive(self.root, result)
        return result

    # рекурсивный обход, добавляем задачи в список
    def _inorder_recursive(self, node, result):
        if node is None:
            return
        # сначала всё что левее (раньше по дедлайну)
        self._inorder_recursive(node.left, result)
        # потом сам узел
        result.append(node.task)
        # потом всё что правее (позже по дедлайну)
        self._inorder_recursive(node.right, result)

    # ищем задачу с самым ранним дедлайном - всё время идём влево
    def find_min(self):
        if self.root is None:
            return None
        return self._find_min_node(self.root).task

    def _find_min_node(self, node):
        # если левого ребёнка нет, этот узел и есть минимум
        if node.left is None:
            return node
        return self._find_min_node(node.left)

    # ищем задачу с самым поздним дедлайном - всё время идём вправо
    def find_max(self):
        if self.root is None:
            return None
        return self._find_max_node(self.root).task

    def _find_max_node(self, node):
        # если правого ребёнка нет, этот узел и есть максимум
        if node.right is None:
            return node
        return self._find_max_node(node.right)

    # перестраиваем дерево заново из списка задач
    def rebuild(self, tasks):
        self.root = None
        for task in tasks:
            self.insert(task)


# главный менеджер, который связывает всё вместе
class TaskManager:
    def __init__(self):
        self.tasks = []         # основной список всех задач
        self.undo_stack = Stack()  # стек для отмены действий
        self.task_queue = Queue()  # очередь задач на выполнение
        self.bst = BST()           # дерево для быстрого поиска по дедлайну

    # добавляем новую задачу в систему
    def add_task(self, task):
        self.tasks.append(task)
        # запоминаем действие чтобы потом можно было откатить
        self.undo_stack.push({'action': 'add', 'task': copy.copy(task)})
        # перестраиваем дерево с учётом новой задачи
        self.bst.rebuild(self.tasks)
        print(f"\n  Задача '{task.name}' добавлена.")

    # удаляем задачу по названию
    def delete_task(self, name):
        for task in self.tasks:
            if task.name == name:
                # сохраняем копию перед удалением чтобы можно было восстановить
                self.undo_stack.push({'action': 'delete', 'task': copy.copy(task)})
                self.tasks.remove(task)
                self.bst.rebuild(self.tasks)
                print(f"\n  Задача '{name}' удалена.")
                return
        print(f"\n  Задача с названием '{name}' не найдена.")

    # изменяем поля задачи по названию
    def edit_task(self, name, new_priority=None, new_duration=None, new_deadline=None):
        for task in self.tasks:
            if task.name == name:
                # сохраняем старое состояние задачи перед изменением
                self.undo_stack.push({'action': 'edit', 'task': copy.copy(task)})
                if new_priority is not None:
                    task.priority = new_priority
                if new_duration is not None:
                    task.duration = new_duration
                if new_deadline is not None:
                    task.deadline = new_deadline
                # дерево нужно перестроить потому что дедлайн мог измениться
                self.bst.rebuild(self.tasks)
                print(f"\n  Задача '{name}' изменена.")
                return
        print(f"\n  Задача с названием '{name}' не найдена.")

    # откатываем последнее действие
    def undo(self):
        action = self.undo_stack.pop()
        if action is None:
            print("\n  Нечего отменять, история пуста.")
            return

        if action['action'] == 'add':
            # отменяем добавление - просто удаляем задачу из списка
            self.tasks = [t for t in self.tasks if t.name != action['task'].name]
            print(f"\n  Отменено добавление задачи '{action['task'].name}'.")

        elif action['action'] == 'delete':
            # отменяем удаление - возвращаем задачу в список
            self.tasks.append(action['task'])
            print(f"\n  Задача '{action['task'].name}' восстановлена.")

        elif action['action'] == 'edit':
            # отменяем изменение - находим задачу и перезаписываем поля старыми значениями
            for i, task in enumerate(self.tasks):
                if task.name == action['task'].name:
                    self.tasks[i] = action['task']
                    break
            print(f"\n  Изменения задачи '{action['task'].name}' отменены.")

        # после любой отмены перестраиваем дерево
        self.bst.rebuild(self.tasks)

    # добавляем задачу в очередь на выполнение по названию
    def enqueue_task(self, name):
        for task in self.tasks:
            if task.name == name:
                self.task_queue.enqueue(task)
                print(f"\n  Задача '{name}' добавлена в очередь.")
                return
        print(f"\n  Задача с названием '{name}' не найдена.")

    # выполняем первую задачу из очереди
    def execute_next(self):
        task = self.task_queue.dequeue()
        if task is None:
            print("\n  Очередь пуста.")
        else:
            print(f"\n  Выполняем задачу:\n{task}")

    # показываем что сейчас в очереди
    def show_queue(self):
        if self.task_queue.is_empty():
            print("\n  Очередь пуста.")
            return
        print(f"\n  В очереди {self.task_queue.size()} задач:")
        for i, task in enumerate(self.task_queue.items, start=1):
            print(f"\n  [{i}]\n{task}")

    # показываем все задачи в порядке дедлайна через обход BST
    def show_by_deadline(self):
        if not self.tasks:
            print("\n  Задач нет.")
            return
        ordered = self.bst.inorder()
        print(f"\n  Все задачи по дедлайну ({len(ordered)} шт.):")
        for i, task in enumerate(ordered, start=1):
            print(f"\n  [{i}]\n{task}")

    # ищем задачу с ближайшим дедлайном через BST
    def show_earliest(self):
        task = self.bst.find_min()
        if task is None:
            print("\n  Задач нет.")
        else:
            print(f"\n  Задача с ближайшим дедлайном:\n{task}")

    # ищем задачу с самым поздним дедлайном через BST
    def show_latest(self):
        task = self.bst.find_max()
        if task is None:
            print("\n  Задач нет.")
        else:
            print(f"\n  Задача с самым поздним дедлайном:\n{task}")

    # показываем список всех задач по порядку добавления
    def show_all(self):
        if not self.tasks:
            print("\n  Задач нет.")
            return
        print(f"\n  Все задачи ({len(self.tasks)} шт.):")
        for i, task in enumerate(self.tasks, start=1):
            print(f"\n  [{i}]\n{task}")


# вспомогательные функции для ввода данных

# просим пользователя ввести приоритет и возвращаем строку
def input_priority():
    while True:
        print("  Приоритет: 1 - низкий, 2 - средний, 3 - высокий")
        choice = input("  Выбор: ").strip()
        if choice == '1':
            return "низкий"
        elif choice == '2':
            return "средний"
        elif choice == '3':
            return "высокий"
        else:
            print("    Введите 1, 2 или 3.")

# просим ввести число минут, проверяем что это положительное число
def input_duration():
    while True:
        raw = input("  Время выполнения (мин.): ").strip()
        try:
            minutes = int(raw)
            if minutes <= 0:
                print("    Время должно быть больше нуля.")
            else:
                return minutes
        except ValueError:
            print("    Введите целое число.")

# просим ввести дату в формате ДД.ММ.ГГГГ и возвращаем объект date
def input_deadline():
    while True:
        raw = input("  Дедлайн (ДД.ММ.ГГГГ): ").strip()
        try:
            deadline = datetime.strptime(raw, "%d.%m.%Y").date()
            return deadline
        except ValueError:
            print("    Неверный формат, нужно: ДД.ММ.ГГГГ (например 15.06.2025).")


# главная функция с меню и основным циклом
def main():
    manager = TaskManager()
    print("\n  *Система управления задачами*")

    while True:
        # выводим меню каждую итерацию
        print("\n" + "=" * 40)
        print("  МЕНЮ:")
        print("  1.  Добавить задачу")
        print("  2.  Удалить задачу")
        print("  3.  Изменить задачу")
        print("  4.  Отменить последнее действие (undo)")
        print("  5.  Показать очередь на исполнение")
        print("  6.  Добавить задачу в очередь")
        print("  7.  Выполнить первую задачу из очереди")
        print("  8.  Показать все задачи по дедлайну (BST)")
        print("  9.  Найти задачу с ближайшим дедлайном")
        print("  10. Найти задачу с самым поздним дедлайном")
        print("  11. Показать все задачи")
        print("  0.  Выход")
        print("=" * 40)

        choice = input("  Выбор: ").strip()

        if choice == '1':
            print("\n  --- Добавление задачи ---")
            name = input("  Название: ").strip()
            if not name:
                print("    Название не может быть пустым.")
                continue
            # проверяем что задача с таким именем ещё не существует
            if any(t.name == name for t in manager.tasks):
                print(f"    Задача '{name}' уже существует.")
                continue
            priority = input_priority()
            duration = input_duration()
            deadline = input_deadline()
            task = Task(name, priority, duration, deadline)
            manager.add_task(task)

        elif choice == '2':
            print("\n  --- Удаление задачи ---")
            manager.show_all()
            name = input("\n  Название задачи для удаления: ").strip()
            manager.delete_task(name)

        elif choice == '3':
            print("\n  --- Изменение задачи ---")
            manager.show_all()
            name = input("\n  Название задачи для изменения: ").strip()
            # проверяем что такая задача вообще есть
            if not any(t.name == name for t in manager.tasks):
                print(f"\n    Задача '{name}' не найдена.")
                continue
            print("  Что менять? (оставьте пустым чтобы не менять)")
            # для каждого поля спрашиваем хочет ли пользователь его менять
            new_priority = None
            change = input("  Изменить приоритет? (да/нет): ").strip().lower()
            if change in ('да', 'д', 'yes', 'y'):
                new_priority = input_priority()

            new_duration = None
            change = input("  Изменить время выполнения? (да/нет): ").strip().lower()
            if change in ('да', 'д', 'yes', 'y'):
                new_duration = input_duration()

            new_deadline = None
            change = input("  Изменить дедлайн? (да/нет): ").strip().lower()
            if change in ('да', 'д', 'yes', 'y'):
                new_deadline = input_deadline()

            manager.edit_task(name, new_priority, new_duration, new_deadline)

        elif choice == '4':
            manager.undo()

        elif choice == '5':
            manager.show_queue()

        elif choice == '6':
            print("\n  --- Добавление в очередь ---")
            manager.show_all()
            name = input("\n  Название задачи: ").strip()
            manager.enqueue_task(name)

        elif choice == '7':
            manager.execute_next()

        elif choice == '8':
            manager.show_by_deadline()

        elif choice == '9':
            manager.show_earliest()

        elif choice == '10':
            manager.show_latest()

        elif choice == '11':
            manager.show_all()

        elif choice == '0':
            print("\n  До свидания!")
            break

        else:
            print("\n    Неверный пункт меню, попробуйте ещё раз.")


# запускаем main только если файл запущен напрямую, не импортирован
if __name__ == "__main__":
    main()
