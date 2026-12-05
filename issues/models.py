from abc import ABC, abstractmethod

from django.db import models


STATUSES = {"open", "in_progress", "resolved", "closed"}
PRIORITIES = {"low", "medium", "high", "critical"}


class BaseEntity(ABC):
    @abstractmethod
    def validate(self):
        pass

    def to_dict(self):
        return dict(self.__dict__)


class Reporter(BaseEntity):
    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Name cannot be empty")
        if not isinstance(self.email, str) or "@" not in self.email:
            raise ValueError("Invalid email")
        if not isinstance(self.team, str) or not self.team.strip():
            raise ValueError("Team cannot be empty")


class Issue(BaseEntity):
    def __init__(self, id, title, description, status, priority, reporter_id):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id

    def validate(self):
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Title cannot be empty")
        if not isinstance(self.status, str) or self.status not in STATUSES:
            raise ValueError("Invalid status")
        if not isinstance(self.priority, str) or self.priority not in PRIORITIES:
            raise ValueError("Invalid priority")
        if not isinstance(self.description, str):
            raise ValueError("Description must be text")

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"


class ReporterRecord(models.Model):
    id = models.PositiveIntegerField(primary_key=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=254)
    team = models.CharField(max_length=100)

    class Meta:
        db_table = "reporters"

    def to_entity(self):
        return Reporter(self.pk, self.name, self.email, self.team)


class IssueRecord(models.Model):
    id = models.PositiveIntegerField(primary_key=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20)
    priority = models.CharField(max_length=10)
    reporter = models.ForeignKey(
        ReporterRecord,
        on_delete=models.PROTECT,
        related_name="issues",
        db_column="reporter_id",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "issues"

    def to_entity(self):
        issue_class = {
            "critical": CriticalIssue,
            "low": LowPriorityIssue,
        }.get(self.priority, Issue)
        return issue_class(
            self.pk,
            self.title,
            self.description,
            self.status,
            self.priority,
            self.reporter_id,
        )