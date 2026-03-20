import json

from src.tools.it_support_tools import (
    get_server_health,
    fetch_recent_logs,
    restart_service,
    escalate_to_engineer,
)


# -------------------------------
# Tests for get_server_health
# -------------------------------

def test_get_server_health_payment_server():
    result = json.loads(get_server_health("payment-server-01"))
    assert result["cpu"] == "98%"
    assert result["memory"] == "40%"
    assert result["status"] == "Warning"


def test_get_server_health_healthy_server():
    result = json.loads(get_server_health("db-node-02"))
    assert result["cpu"] == "12%"
    assert result["memory"] == "60%"
    assert result["status"] == "Healthy"


def test_get_server_health_unknown_server():
    result = json.loads(get_server_health("unknown-server-99"))
    assert result["error"] == "Server not found. Check the ID."


def test_get_server_health_returns_json_string():
    result = get_server_health("frontend-node-04")
    assert isinstance(result, str)
    parsed = json.loads(result)
    assert parsed["status"] == "Healthy"


# -------------------------------
# Tests for fetch_recent_logs
# -------------------------------

def test_fetch_recent_logs_default_lines():
    result = json.loads(fetch_recent_logs("payment-server-01"))
    assert "logs" in result
    assert len(result["logs"]) == 5
    assert result["logs"][0] == "[INFO] Request received /pay/v1"


def test_fetch_recent_logs_custom_lines():
    result = json.loads(fetch_recent_logs("db-node-02", lines=2))
    assert "logs" in result
    assert len(result["logs"]) == 2
    assert result["logs"] == [
        "[INFO] Backup started",
        "[INFO] Backup completed successfully",
    ]


def test_fetch_recent_logs_unknown_server():
    result = json.loads(fetch_recent_logs("unknown-server-99"))
    assert "logs" in result
    assert result["logs"] == [
        "[INFO] System stable",
        "[INFO] Heartbeat signal received",
    ]


def test_fetch_recent_logs_more_than_available():
    result = json.loads(fetch_recent_logs("frontend-node-04", lines=10))
    assert "logs" in result
    assert len(result["logs"]) == 5


def test_fetch_recent_logs_returns_json_string():
    result = fetch_recent_logs("search-index-09")
    assert isinstance(result, str)
    parsed = json.loads(result)
    assert "logs" in parsed


# -------------------------------
# Tests for restart_service
# -------------------------------

def test_restart_service_success():
    result = json.loads(restart_service("payment-server-01"))
    assert result["status"] == "success"
    assert result["message"] == "Server payment-server-01 restarted successfully"


def test_restart_service_returns_json_string():
    result = restart_service("auth-service-03")
    assert isinstance(result, str)
    parsed = json.loads(result)
    assert parsed["status"] == "success"


# -------------------------------
# Tests for escalate_to_engineer
# -------------------------------

def test_escalate_to_engineer_success():
    summary = "Dependency failure detected in search-index-09"
    result = json.loads(escalate_to_engineer(summary))
    assert result["status"] == "ticket_created"
    assert result["message"] == "Escalation ticket created successfully"
    assert result["summary"] == summary


def test_escalate_to_engineer_returns_json_string():
    result = escalate_to_engineer("Memory leak suspected in auth-service-03")
    assert isinstance(result, str)
    parsed = json.loads(result)
    assert parsed["status"] == "ticket_created"