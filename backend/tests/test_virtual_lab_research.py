from fastapi.testclient import TestClient

from main import app


def test_create_virtual_lab_task_stops_at_confirmation_checkpoint():
    client = TestClient(app)

    response = client.post(
        "/api/virtual-lab/tasks",
        json={
            "query": "调研虚拟物理实验室竞品",
            "competitors": ["NOBOOK", "PhET"],
            "experiment_topic": "初中电学：让小灯泡亮起来",
            "focus_dimensions": ["产品定位", "交互功能"],
            "meeting_notes": "# 会议纪要\n老板要看一个最小实验闭环",
            "faq": "# FAQ\nNOBOOK 更完整，PhET 更轻量",
            "deep_research": "# 深度调研\n优先对比交互与单次课堂适配",
            "links": ["https://example.com/nobook", "https://example.com/phet"],
            "research_questions": ["第一版该不该只做一个实验？"],
            "use_demo": False,
        },
    )

    assert response.status_code == 200
    payload = response.json()

    assert payload["task_id"]
    assert payload["status"] == "needs_confirmation"
    assert payload["experiment_topic"] == "初中电学：让小灯泡亮起来"
    assert payload["competitors"] == ["NOBOOK", "PhET"]
    assert payload["research_loop"] == [
        "进入实验",
        "理解目标",
        "实验操作",
        "即时反馈",
        "现象观察",
        "结论沉淀",
        "数据回收",
        "付费预留",
    ]


def test_confirm_virtual_lab_task_generates_minimal_closed_loop_report():
    client = TestClient(app)

    created = client.post(
        "/api/virtual-lab/tasks",
        json={
            "query": "调研虚拟物理实验室竞品",
            "competitors": ["NOBOOK", "PhET"],
            "experiment_topic": "初中电学：让小灯泡亮起来",
            "focus_dimensions": ["产品定位", "交互功能"],
            "meeting_notes": "# 会议纪要\n老板要看一个最小实验闭环",
            "faq": "# FAQ\nNOBOOK 更完整，PhET 更轻量",
            "deep_research": "# 深度调研\n优先对比交互与单次课堂适配",
            "links": ["https://example.com/nobook", "https://example.com/phet"],
            "research_questions": ["第一版该不该只做一个实验？"],
            "use_demo": False,
        },
    )
    assert created.status_code == 200
    task = created.json()
    assert task["status"] == "needs_confirmation"

    confirm = client.post(f"/api/virtual-lab/tasks/{task['task_id']}/confirm")

    assert confirm.status_code == 200
    confirmed = confirm.json()
    assert confirmed["status"] == "report_ready"

    report_response = client.get(f"/api/virtual-lab/tasks/{task['task_id']}/report")

    assert report_response.status_code == 200
    report = report_response.json()
    assert report["task_id"] == task["task_id"]
    assert "# Final Report" in report["markdown_report"]
    assert "Boss Summary" in report["markdown_report"]
    assert "# Research Draft" in report["research_draft"]
