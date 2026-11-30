from datetime import date, timedelta
from models import Member, Absence, Task, Priority


def calculate_individual_capacity(
    members: list[Member],
    absences: list[Absence],
    sprint_start: date,
    sprint_end: date,
    focus_factor: float = 0.8,
) -> dict[int, float]:
    """
    Рассчитывает доступные часы для каждого сотрудника индивидуально.
    Возвращает словарь {member_id: available_hours}.
    """
    member_hours = {}
    
    # Считаем рабочие дни в спринте
    working_days = 0
    current_day = sprint_start
    while current_day <= sprint_end:
        if current_day.weekday() < 5:
            working_days += 1
        current_day += timedelta(days=1)
    
    for member in members:
        absent_days = 0
        for absence in absences:
            if absence.member_id == member.id:
                start = max(absence.start_date, sprint_start)
                end = min(absence.end_date, sprint_end)
                if start <= end:
                    days = (end - start).days + 1
                    for d in range(days):
                        check_date = start + timedelta(days=d)
                        if check_date.weekday() < 5:
                            absent_days += 1
        
        available_days = working_days - absent_days
        # Применяем коэффициент фокуса к индивидуальной емкости
        member_hours[member.id] = available_days * member.hours_per_day * focus_factor
        
    return member_hours


def assign_tasks_to_sprint(
    members: list[Member],
    tasks: list[Task],
    member_hours: dict[int, float],
) -> list[dict]:
    """
    Жадный алгоритм распределения задач с учетом ролей и загрузки.
    Возвращает список словарей: {"task": Task, "member": Member or None}
    """
    priority_order = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}
    sorted_tasks = sorted(tasks, key=lambda t: priority_order.get(t.priority, 1))
    
    assignments = []
    
    for task in sorted_tasks:
        assigned_member = None
        
        # Ищем подходящего сотрудника
        # Сначала ищем точное совпадение роли
        for member in members:
            if member.role == task.required_role and member_hours.get(member.id, 0) >= task.estimated_hours:
                assigned_member = member
                break
                
        # Если не нашли по роли, ищем любого свободного (если задача универсальная или нет специалистов)
        if not assigned_member and task.required_role == "Any":
            for member in members:
                if member_hours.get(member.id, 0) >= task.estimated_hours:
                    assigned_member = member
                    break
                    
        # Если нашли, вычитаем часы
        if assigned_member:
            member_hours[assigned_member.id] -= task.estimated_hours
            
        assignments.append({
            "task": task,
            "member": assigned_member
        })
        
    return assignments