import streamlit as st
import json
import os
import uuid
from datetime import datetime

FILE_NAME = "tasks.json"


def load_tasks():
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return []


def save_tasks(tasks):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)


# Загрузка задач
tasks = load_tasks()

# Добавляем ID старым задачам
ids_added = False

for task in tasks:
    if "id" not in task:
        task["id"] = str(uuid.uuid4())
        ids_added = True

if ids_added:
    save_tasks(tasks)

# Приоритеты
priority_order = {
    "Высокий": 3,
    "Средний": 2,
    "Низкий": 1
}

# Сортировка:
# 1. Невыполненные выше выполненных
# 2. Высокий > Средний > Низкий
tasks.sort(
    key=lambda x: (
        x.get("completed", False),
        -priority_order.get(
            x.get("priority", "Низкий"),
            0
        )
    )
)

st.title("Менеджер задач")

# ======================
# Добавление задачи
# ======================

st.header("Добавление задачи")

with st.form("add_task_form"):

    title = st.text_input("Название задачи")

    priority = st.selectbox(
        "Приоритет",
        ["Высокий", "Средний", "Низкий"]
    )

    submitted = st.form_submit_button("Добавить")

    if submitted and title.strip():

        tasks.append(
            {
                "id": str(uuid.uuid4()),
                "title": title,
                "priority": priority,
                "completed": False,
                "created": datetime.now().strftime(
                    "%d.%m.%Y %H:%M"
                )
            }
        )

        save_tasks(tasks)

        st.success("Задача добавлена")

        st.rerun()

# ======================
# Статистика
# ======================

st.divider()

total_tasks = len(tasks)

completed_tasks = sum(
    1 for task in tasks
    if task.get("completed", False)
)

active_tasks = total_tasks - completed_tasks

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Всего задач", total_tasks)

with col2:
    st.metric("Выполнено", completed_tasks)

with col3:
    st.metric("Активно", active_tasks)

# ======================
# Импорт
# ======================

st.divider()

st.header("Импорт задач")

uploaded_file = st.file_uploader(
    "Выберите JSON-файл",
    type=["json"]
)

if uploaded_file is not None:

    if st.button("Импортировать"):

        try:

            imported_tasks = json.load(uploaded_file)

            if not isinstance(imported_tasks, list):
                st.error(
                    "Файл должен содержать список задач."
                )
                st.stop()

            required_fields = {
                "title",
                "priority",
                "completed"
            }

            for task in imported_tasks:

                if not required_fields.issubset(task):
                    st.error(
                        "Некорректная структура файла."
                    )
                    st.stop()

                if "id" not in task:
                    task["id"] = str(uuid.uuid4())

                if "created" not in task:
                    task["created"] = datetime.now().strftime(
                        "%d.%m.%Y %H:%M"
                    )

            tasks.extend(imported_tasks)

            save_tasks(tasks)

            st.success(
                f"Импортировано задач: {len(imported_tasks)}"
            )

            st.rerun()

        except Exception as e:

            st.error(
                f"Ошибка загрузки файла: {e}"
            )

# ======================
# Экспорт
# ======================

st.divider()

st.header("Экспорт задач")

tasks_json = json.dumps(
    tasks,
    ensure_ascii=False,
    indent=4
)

st.download_button(
    label="Скачать список задач",
    data=tasks_json,
    file_name="tasks_export.json",
    mime="application/json"
)

# ======================
# Фильтр
# ======================

st.divider()

show_completed = st.checkbox(
    "Показывать выполненные задачи",
    value=True
)

# ======================
# Список задач
# ======================

st.header("Список задач")

visible_tasks = []

for task in tasks:

    if (
        not show_completed
        and task.get("completed", False)
    ):
        continue

    visible_tasks.append(task)

if not visible_tasks:
    st.info("Нет задач для отображения")

for task in tasks:

    if (
        not show_completed
        and task.get("completed", False)
    ):
        continue

    col1, col2, col3 = st.columns([5, 2, 2])

    with col1:

        if task.get("completed", False):
            st.write(
                f"✔ Выполнено | {task['title']}"
            )
        else:
            st.write(task["title"])

        st.caption(
            f"Приоритет: {task.get('priority', 'Не указан')}"
        )

        if "created" in task:
            st.caption(
                f"Создано: {task['created']}"
            )

    with col2:

        completed = st.checkbox(
            "Готово",
            value=task.get("completed", False),
            key=f"check_{task['id']}"
        )

        if completed != task.get(
            "completed",
            False
        ):

            task["completed"] = completed

            save_tasks(tasks)

            st.rerun()

    with col3:

        if st.button(
            "Удалить",
            key=f"delete_{task['id']}"
        ):

            tasks.remove(task)

            save_tasks(tasks)

            st.rerun()
