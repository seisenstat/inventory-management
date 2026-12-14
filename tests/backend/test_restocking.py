"""
Tests for restocking endpoints (recommendations and submitted orders).
"""
import pytest


class TestRestockingRecommendations:
    """Test suite for GET /api/restocking/recommendations."""

    def test_zero_budget_returns_no_items(self, client):
        data = client.get("/api/restocking/recommendations?budget=0").json()
        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["remaining_budget"] == 0

    @pytest.mark.parametrize("budget", [500, 5000, 20000, 60000, 1000000])
    def test_never_exceeds_budget(self, client, budget):
        data = client.get(f"/api/restocking/recommendations?budget={budget}").json()
        assert data["total_cost"] <= budget
        assert data["total_cost"] + data["remaining_budget"] == pytest.approx(budget)
        assert sum(i["line_cost"] for i in data["items"]) == pytest.approx(data["total_cost"])

    def test_excludes_decreasing_trend(self, client):
        trends = {f["item_sku"]: f["trend"] for f in client.get("/api/demand").json()}
        data = client.get("/api/restocking/recommendations?budget=1000000").json()
        assert data["items"], "a huge budget should recommend something"
        assert all(trends[i["sku"]] != "decreasing" for i in data["items"])

    def test_larger_budget_spends_at_least_as_much(self, client):
        small = client.get("/api/restocking/recommendations?budget=20000").json()
        large = client.get("/api/restocking/recommendations?budget=80000").json()
        assert large["total_cost"] >= small["total_cost"]

    def test_highest_growth_item_ranked_first(self, client):
        items = client.get("/api/restocking/recommendations?budget=1000000").json()["items"]
        forecasts = {f["item_sku"]: f for f in client.get("/api/demand").json()}

        def growth(sku):
            f = forecasts[sku]
            return (f["forecasted_demand"] - f["current_demand"]) / f["current_demand"]

        growths = [growth(i["sku"]) for i in items]
        assert growths == sorted(growths, reverse=True)


class TestRestockingOrders:
    """Test suite for POST/GET /api/restocking/orders."""

    def test_create_order_uses_server_prices_and_longest_lead_time(self, client):
        forecasts = {f["item_sku"]: f for f in client.get("/api/demand").json()}
        skus = ["WDG-001", "GSK-203"]
        payload = {"items": [{"sku": s, "quantity": 10} for s in skus]}

        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 201

        order = response.json()
        assert order["status"] == "Submitted"
        assert order["order_number"].startswith("RST-")
        assert order["total_value"] == pytest.approx(
            sum(10 * forecasts[s]["unit_cost"] for s in skus)
        )
        assert order["lead_time_days"] == max(forecasts[s]["lead_time_days"] for s in skus)

        # The new order must be retrievable from the list endpoint. The list is
        # shared in-memory state, so look the order up rather than counting.
        listed = client.get("/api/restocking/orders").json()
        assert any(o["order_number"] == order["order_number"] for o in listed)

    def test_rejects_empty_order(self, client):
        response = client.post("/api/restocking/orders", json={"items": []})
        assert response.status_code == 400

    def test_rejects_unknown_sku(self, client):
        response = client.post(
            "/api/restocking/orders", json={"items": [{"sku": "NOPE-000", "quantity": 1}]}
        )
        assert response.status_code == 400

    def test_rejects_non_positive_quantity(self, client):
        response = client.post(
            "/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 0}]}
        )
        assert response.status_code == 400
