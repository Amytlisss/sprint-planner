import pytest
from fastapi.testclient import TestClient
from main import app
from database import engine, Base, SessionLocal


# Создаём тестовую БД перед запуском тестов
@pytest.fixture(autouse=True)
def setup_test_db():
    """Создаёт чистую БД перед каждым тестом и удаляет после."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


class TestMembersAPI:
    """Тесты API для работы с сотрудниками."""

    def test_create_member(self):
        """Создание нового сотрудника."""
        response = client.post("/members", json={
            "name": "Тестовый",
            "role": "Tester",
            "hours_per_day": 6,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Тестовый"
        assert data["role"] == "Tester"

    def test_get_members(self):
        """Получение списка сотрудников."""
        client.post("/members", json={"name": "Вася", "role": "Dev", "hours_per_day": 8})
        response = client.get("/members")
        assert response.status_code == 200
        assert len(response.json()) == 1

    def test_delete_member_soft(self):
        """Мягкое удаление сотрудника (is_active = False)."""
        create_resp = client.post("/members", json={"name": "Вася", "role": "Dev", "hours_per_day": 8})
        member_id = create_resp.json()["id"]
        
        response = client.delete(f"/members/{member_id}")
        assert response.status_code == 200
        
        # Сотрудник не должен возвращаться в обычном списке
        response = client.get("/members")
        assert len(response.json()) == 0
        
        # Но должен возвращаться при запросе неактивных
        response = client.get("/members?include_inactive=true")
        assert len(response.json()) == 1
        assert response.json()[0]["is_active"] is False


class TestTasksAPI:
    """Тесты API для работы с задачами."""

    def test_create_task(self):
        """Создание новой задачи."""
        response = client.post("/tasks", json={
            "title": "Тестовая задача",
            "estimated_hours": 10,
            "priority": "high",
            "required_role": "Any",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Тестовая задача"

    def test_get_tasks(self):
        """Получение списка задач."""
        client.post("/tasks", json={"title": "Task 1", "estimated_hours": 5, "priority": "low"})
        response = client.get("/tasks")
        assert response.status_code == 200
        assert len(response.json()) == 1


class TestSprintCalculation:
    """Тесты API для расчёта спринта."""

    def _create_member(self):
        return client.post("/members", json={"name": "Вася", "role": "Dev", "hours_per_day": 8}).json()

    def _create_task(self, title, hours, priority):
        return client.post("/tasks", json={
            "title": title,
            "estimated_hours": hours,
            "priority": priority,
            "required_role": "Any",
        }).json()

    def test_calculate_sprint_success(self):
        """Успешный расчёт спринта."""
        self._create_member()
        self._create_task("Task 1", 10, "high")
        
        response = client.post("/sprints/calculate", json={
            "name": "Test Sprint",
            "start_date": "2026-11-16",
            "end_date": "2026-11-27",
            "focus_factor": 0.8,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["total_capacity_hours"] > 0
        assert len(data["assignments"]) == 1

    def test_calculate_sprint_no_members(self):
        """Расчёт без сотрудников должен вернуть ошибку."""
        self._create_task("Task 1", 10, "high")
        
        response = client.post("/sprints/calculate", json={
            "name": "Test Sprint",
            "start_date": "2026-11-16",
            "end_date": "2026-11-27",
            "focus_factor": 0.8,
        })
        assert response.status_code == 400

    def test_calculate_sprint_no_tasks(self):
        """Расчёт без задач должен вернуть ошибку."""
        self._create_member()
        
        response = client.post("/sprints/calculate", json={
            "name": "Test Sprint",
            "start_date": "2026-11-16",
            "end_date": "2026-11-27",
            "focus_factor": 0.8,
        })
        assert response.status_code == 400