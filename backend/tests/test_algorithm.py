import pytest
from datetime import date, timedelta
from models import Member, Absence, Task, Priority
from algorithm import calculate_individual_capacity, assign_tasks_to_sprint


# Вспомогательные функции для создания тестовых объектов
def make_member(id, name, role, hours_per_day=8):
    return Member(id=id, name=name, role=role, hours_per_day=hours_per_day, is_active=True)


def make_absence(id, member_id, start_date, end_date, reason="Отпуск"):
    return Absence(id=id, member_id=member_id, start_date=start_date, end_date=end_date, reason=reason)


def make_task(id, title, hours, priority, required_role="Any"):
    return Task(id=id, title=title, estimated_hours=hours, priority=priority, required_role=required_role, is_active=True)


class TestCalculateIndividualCapacity:
    """Тесты функции расчёта индивидуальной ёмкости сотрудников."""

    def test_basic_capacity_without_absences(self):
        """Базовый расчёт без отсутствий: 10 рабочих дней * 8 часов * 0.8 = 64 часа."""
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        absences = []
        start = date(2026, 11, 16)  # Понедельник
        end = date(2026, 11, 27)    # Пятница (10 рабочих дней)
        
        result = calculate_individual_capacity(members, absences, start, end, 0.8)
        
        assert result[1] == 64.0

    def test_capacity_with_absences(self):
        """Расчёт с учётом отпуска: 10 рабочих дней минус 3 дня отпуска = 7 дней * 8 * 0.8 = 44.8."""
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        absences = [make_absence(1, 1, date(2026, 11, 18), date(2026, 11, 20), "Отпуск")]
        start = date(2026, 11, 16)
        end = date(2026, 11, 27)
        
        result = calculate_individual_capacity(members, absences, start, end, 0.8)
        
        # Используем approx для корректного сравнения float
        assert result[1] == pytest.approx(44.8)


    def test_overlapping_absences_counted_once(self):
        """Пересекающиеся отсутствия должны учитываться один раз.
        Отпуск 18-20 (ср-пт) и больничный 19-22 (чт-вс).
        Уникальные рабочие дни отсутствия: 18, 19, 20 = 3 дня (21, 22 — выходные).
        Итого: 10 - 3 = 7 дней * 8 * 0.8 = 44.8.
        """
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        absences = [
            make_absence(1, 1, date(2026, 11, 18), date(2026, 11, 20), "Отпуск"),
            make_absence(2, 1, date(2026, 11, 19), date(2026, 11, 22), "Больничный"),
        ]
        start = date(2026, 11, 16)
        end = date(2026, 11, 27)
        
        result = calculate_individual_capacity(members, absences, start, end, 0.8)
        
        # 10 рабочих дней - 3 уникальных рабочих дня отсутствия = 7 * 8 * 0.8
        assert result[1] == pytest.approx(44.8)

    def test_weekends_excluded(self):
        """Выходные дни не должны учитываться в расчёте."""
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        absences = []
        # Спринт с субботы по воскресенье (0 рабочих дней)
        start = date(2026, 11, 21)  # Суббота
        end = date(2026, 11, 22)    # Воскресенье
        
        result = calculate_individual_capacity(members, absences, start, end, 0.8)
        
        assert result[1] == 0.0

    def test_focus_factor_applied(self):
        """Коэффициент фокуса должен применяться к результату."""
        members = [make_member(1, "Вася", "Backend Dev", 10)]
        absences = []
        start = date(2026, 11, 16)
        end = date(2026, 11, 16)  # 1 рабочий день
        
        result = calculate_individual_capacity(members, absences, start, end, 0.5)
        
        # 1 день * 10 часов * 0.5 = 5.0
        assert result[1] == 5.0

    def test_overlapping_absences_within_workdays(self):
        """Два пересекающихся отпуска полностью в рабочие дни.
        Отпуск 16-18 (пн-ср) и больничный 17-19 (вт-чт).
        Уникальные рабочие дни: 16, 17, 18, 19 = 4 дня.
        Без исправления было бы 3 + 3 = 6 дней.
        Итого: 10 - 4 = 6 дней * 8 * 0.8 = 38.4.
        """
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        absences = [
            make_absence(1, 1, date(2026, 11, 16), date(2026, 11, 18), "Отпуск"),
            make_absence(2, 1, date(2026, 11, 17), date(2026, 11, 19), "Больничный"),
        ]
        start = date(2026, 11, 16)
        end = date(2026, 11, 27)
        
        result = calculate_individual_capacity(members, absences, start, end, 0.8)
        
        assert result[1] == pytest.approx(38.4)


class TestAssignTasksToSprint:
    """Тесты функции распределения задач по сотрудникам."""

    def test_tasks_assigned_by_priority(self):
        """Задачи с высоким приоритетом должны назначаться первыми."""
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        member_hours = {1: 100.0}
        tasks = [
            make_task(1, "Low task", 10, Priority.LOW),
            make_task(2, "High task", 10, Priority.HIGH),
            make_task(3, "Medium task", 10, Priority.MEDIUM),
        ]
        
        result = assign_tasks_to_sprint(members, tasks, member_hours)
        
        # Первый назначенный — задача с высоким приоритетом
        assert result[0]["task"].id == 2
        assert result[1]["task"].id == 3
        assert result[2]["task"].id == 1

    def test_role_matching(self):
        """Задача с конкретной ролью должна назначаться на сотрудника с такой же ролью."""
        members = [
            make_member(1, "Вася", "Backend Dev", 8),
            make_member(2, "Петя", "Frontend Dev", 8),
        ]
        member_hours = {1: 100.0, 2: 100.0}
        tasks = [make_task(1, "API task", 10, Priority.HIGH, "Backend Dev")]
        
        result = assign_tasks_to_sprint(members, tasks, member_hours)
        
        assert result[0]["member"].id == 1

    def test_role_fallback_to_any_available(self):
        """Если нет сотрудника с нужной ролью, задача назначается на любого свободного."""
        members = [
            make_member(1, "Вася", "Backend Dev", 8),
        ]
        member_hours = {1: 100.0}
        tasks = [make_task(1, "Design task", 10, Priority.HIGH, "Designer")]
        
        result = assign_tasks_to_sprint(members, tasks, member_hours)
        
        # Задача должна быть назначена на Васю, несмотря на несовпадение роли
        assert result[0]["member"].id == 1

    def test_task_skipped_if_no_capacity(self):
        """Если у всех сотрудников не хватает часов, задача не распределяется."""
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        member_hours = {1: 5.0}  # Только 5 часов доступно
        tasks = [make_task(1, "Big task", 10, Priority.HIGH)]
        
        result = assign_tasks_to_sprint(members, tasks, member_hours)
        
        assert result[0]["member"] is None

    def test_hours_decreased_after_assignment(self):
        """После назначения задачи часы сотрудника должны уменьшаться."""
        members = [make_member(1, "Вася", "Backend Dev", 8)]
        member_hours = {1: 20.0}
        tasks = [
            make_task(1, "Task 1", 10, Priority.HIGH),
            make_task(2, "Task 2", 10, Priority.HIGH),
            make_task(3, "Task 3", 10, Priority.HIGH),  # Не должна влезть
        ]
        
        result = assign_tasks_to_sprint(members, tasks, member_hours)
        
        # Первые две задачи назначены, третья — нет
        assert result[0]["member"] is not None
        assert result[1]["member"] is not None
        assert result[2]["member"] is None