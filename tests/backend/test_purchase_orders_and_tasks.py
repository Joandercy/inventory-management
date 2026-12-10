"""
Tests for purchase order and task API endpoints.
"""
import pytest

import main


@pytest.fixture(autouse=True)
def reset_in_memory_state():
    """POs and tasks are mutated in memory by these endpoints; clear them around each
    test so tests stay independent of each other and of the rest of the suite."""
    main.purchase_orders.clear()
    main.tasks.clear()
    yield
    main.purchase_orders.clear()
    main.tasks.clear()


@pytest.fixture
def backlog_item_id(client):
    """A valid backlog item id taken from the API."""
    items = client.get("/api/backlog").json()
    assert len(items) > 0
    return items[0]["id"]


def po_payload(backlog_item_id, **overrides):
    payload = {
        "backlog_item_id": backlog_item_id,
        "supplier_name": "Acme Supply",
        "quantity": 100,
        "unit_cost": 12.5,
        "expected_delivery_date": "2026-01-15",
        "notes": "Rush order",
    }
    payload.update(overrides)
    return payload


class TestPurchaseOrderEndpoints:
    """Test suite for purchase order endpoints."""

    def test_create_purchase_order(self, client, backlog_item_id):
        """Test creating a purchase order for a backlog item."""
        response = client.post("/api/purchase-orders", json=po_payload(backlog_item_id))
        assert response.status_code == 201

        po = response.json()
        assert po["id"].startswith("PO-")
        assert po["backlog_item_id"] == backlog_item_id
        assert po["supplier_name"] == "Acme Supply"
        assert po["quantity"] == 100
        assert abs(po["unit_cost"] - 12.5) < 0.01
        assert po["status"] == "pending"
        assert po["notes"] == "Rush order"
        assert len(po["created_date"]) == 10  # YYYY-MM-DD

    def test_get_purchase_order_by_backlog_item(self, client, backlog_item_id):
        """Test fetching a created PO by its backlog item id."""
        created = client.post("/api/purchase-orders", json=po_payload(backlog_item_id)).json()

        response = client.get(f"/api/purchase-orders/{backlog_item_id}")
        assert response.status_code == 200
        assert response.json() == created

    def test_create_purchase_order_sets_backlog_flag(self, client, backlog_item_id):
        """Test that /api/backlog reports has_purchase_order after a PO is created."""
        client.post("/api/purchase-orders", json=po_payload(backlog_item_id))

        items = client.get("/api/backlog").json()
        flags = {item["id"]: item["has_purchase_order"] for item in items}
        assert flags[backlog_item_id] is True
        assert all(flag is False for item_id, flag in flags.items() if item_id != backlog_item_id)

    def test_get_nonexistent_purchase_order(self, client, backlog_item_id):
        """Test fetching a PO for a backlog item that has none."""
        response = client.get(f"/api/purchase-orders/{backlog_item_id}")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_create_purchase_order_unknown_backlog_item(self, client):
        """Test creating a PO for a backlog item that doesn't exist."""
        response = client.post("/api/purchase-orders", json=po_payload("nonexistent-999"))
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_create_duplicate_purchase_order(self, client, backlog_item_id):
        """Test that a second PO for the same backlog item is rejected."""
        client.post("/api/purchase-orders", json=po_payload(backlog_item_id))

        response = client.post("/api/purchase-orders", json=po_payload(backlog_item_id))
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"].lower()

    @pytest.mark.parametrize("overrides", [
        {"quantity": 0},
        {"unit_cost": 0},
        {"supplier_name": ""},
    ])
    def test_create_purchase_order_invalid_input(self, client, backlog_item_id, overrides):
        """Test that invalid quantities, costs and supplier names are rejected."""
        response = client.post("/api/purchase-orders", json=po_payload(backlog_item_id, **overrides))
        assert response.status_code == 422


class TestTaskEndpoints:
    """Test suite for task endpoints."""

    def test_get_all_tasks_empty(self, client):
        """Test that the task list starts empty."""
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_task(self, client):
        """Test creating a task."""
        response = client.post(
            "/api/tasks",
            json={"title": "Check stock", "priority": "high", "dueDate": "2026-01-10"},
        )
        assert response.status_code == 201

        task = response.json()
        assert isinstance(task["id"], str)
        assert task["id"].startswith("task-")
        assert task["title"] == "Check stock"
        assert task["priority"] == "high"
        assert task["dueDate"] == "2026-01-10"
        assert task["status"] == "pending"

    def test_get_tasks_newest_first(self, client):
        """Test that newly created tasks come first."""
        client.post("/api/tasks", json={"title": "First", "dueDate": "2026-01-10"})
        client.post("/api/tasks", json={"title": "Second", "dueDate": "2026-01-11"})

        titles = [t["title"] for t in client.get("/api/tasks").json()]
        assert titles == ["Second", "First"]

    def test_toggle_task(self, client):
        """Test toggling a task to completed and back."""
        task_id = client.post("/api/tasks", json={"title": "T", "dueDate": "2026-01-10"}).json()["id"]

        response = client.patch(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        response = client.patch(f"/api/tasks/{task_id}")
        assert response.json()["status"] == "pending"

    def test_delete_task(self, client):
        """Test deleting a task."""
        task_id = client.post("/api/tasks", json={"title": "T", "dueDate": "2026-01-10"}).json()["id"]

        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["id"] == task_id
        assert client.get("/api/tasks").json() == []

    @pytest.mark.parametrize("method", ["patch", "delete"])
    def test_nonexistent_task(self, client, method):
        """Test toggling or deleting a task that doesn't exist."""
        response = getattr(client, method)("/api/tasks/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.parametrize("payload", [
        {"title": "", "dueDate": "2026-01-10"},
        {"title": "T", "dueDate": "2026-01-10", "priority": "urgent"},
        {"title": "T"},
    ])
    def test_create_task_invalid_input(self, client, payload):
        """Test that empty titles, unknown priorities and missing due dates are rejected."""
        response = client.post("/api/tasks", json=payload)
        assert response.status_code == 422
