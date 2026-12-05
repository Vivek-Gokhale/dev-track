import json

from django.test import TestCase


class DevTrackApiTests(TestCase):
    def test_create_reporter_and_priority_issue(self):
        reporter_response = self.client.post(
            "/api/reporters/",
            data=json.dumps({"id": 1, "name": "Ada Lovelace", "email": "ada@example.com", "team": "backend"}),
            content_type="application/json",
        )
        self.assertEqual(reporter_response.status_code, 201)
        self.assertEqual(
            self.client.get("/api/reporters/?id=1").json()["name"],
            "Ada Lovelace",
        )

        issue_response = self.client.post(
            "/api/issues/",
            data=json.dumps({
                "id": 1,
                "title": "Login button broken",
                "description": "Cannot tap on mobile",
                "status": "open",
                "priority": "critical",
                "reporter_id": 1,
            }),
            content_type="application/json",
        )
        self.assertEqual(issue_response.status_code, 201)
        self.assertEqual(
            issue_response.json()["message"],
            "[URGENT] Login button broken — needs immediate attention",
        )
        self.assertEqual(self.client.get("/api/issues/?status=open").json()[0]["id"], 1)
        self.assertEqual(self.client.get("/api/issues/?id=1").json()["id"], 1)

        low_priority_response = self.client.post(
            "/api/issues/",
            data=json.dumps({
                "id": 2,
                "title": "Tidy old logs",
                "description": "",
                "status": "open",
                "priority": "low",
                "reporter_id": 1,
            }),
            content_type="application/json",
        )
        self.assertEqual(low_priority_response.status_code, 201)
        self.assertEqual(
            low_priority_response.json()["message"],
            "Tidy old logs — low priority, handle when free",
        )

    def test_empty_title_returns_validation_error(self):
        response = self.client.post(
            "/api/issues/",
            data=json.dumps({
                "id": 1,
                "title": "",
                "description": "Details",
                "status": "open",
                "priority": "high",
                "reporter_id": 1,
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"error": "Title cannot be empty"})

    def test_missing_issue_returns_not_found(self):
        response = self.client.get("/api/issues/?id=404")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"error": "Issue not found"})