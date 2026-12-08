def add_task(tasks, task_name, priority="中"):
    tasks[task_name] = priority
    print(f"タスク追加: {task_name} (優先度: {priority})")
    
def show_tasks(tasks):
    if not tasks:
        print("タスクはありません")
        return
    print("--- タスク一覧 ---")
    for name, priority in tasks.items():
        print(f"- {name}: {priority}")

# メイン処理
tasks = {}

add_task(tasks, "Wordの復習", "高")
add_task(tasks, "Pythonの関数練習")
add_task(tasks, "Gitの確認", "低")

show_tasks(tasks)
