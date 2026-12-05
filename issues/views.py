import json

from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import (
    CriticalIssue,
    Issue,
    IssueRecord,
    LowPriorityIssue,
    Reporter,
    ReporterRecord,
)


def _read_json_body(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse({"error": "Invalid JSON body"}, status=400)
    if not isinstance(data, dict):
        return None, JsonResponse({"error": "JSON body must be an object"}, status=400)
    return data, None


def _require_integer_id(data, field="id"):
    record_id = data.get(field)
    if type(record_id) is not int or record_id < 1:
        raise ValueError(f"{field.replace('_', ' ').capitalize()} must be a positive integer")
    return record_id


def _parse_query_id(raw_id):
    try:
        record_id = int(raw_id)
    except (TypeError, ValueError):
        return None, JsonResponse({"error": "ID must be an integer"}, status=400)
    if record_id < 1:
        return None, JsonResponse({"error": "ID must be a positive integer"}, status=400)
    return record_id, None


@csrf_exempt
def reporters(request):
    if request.method == "GET":
        raw_id = request.GET.get("id")
        if raw_id is not None:
            reporter_id, error = _parse_query_id(raw_id)
            if error:
                return error
            record = ReporterRecord.objects.filter(pk=reporter_id).first()
            if record is None:
                return JsonResponse({"error": "Reporter not found"}, status=404)
            return JsonResponse(record.to_entity().to_dict(), status=200)
        records = ReporterRecord.objects.order_by("id")
        return JsonResponse(
            [record.to_entity().to_dict() for record in records],
            safe=False,
            status=200,
        )

    if request.method == "POST":
        data, error = _read_json_body(request)
        if error:
            return error
        try:
            reporter = Reporter(
                _require_integer_id(data),
                data.get("name"),
                data.get("email"),
                data.get("team"),
            )
            reporter.validate()
            if ReporterRecord.objects.filter(pk=reporter.id).exists():
                return JsonResponse({"error": "Reporter ID already exists"}, status=400)
        except (ValueError, KeyError) as validation_error:
            return JsonResponse({"error": str(validation_error)}, status=400)
        try:
            with transaction.atomic():
                ReporterRecord.objects.create(
                    id=reporter.id,
                    name=reporter.name,
                    email=reporter.email,
                    team=reporter.team,
                )
        except IntegrityError:
            return JsonResponse({"error": "Reporter ID already exists"}, status=400)
        return JsonResponse(reporter.to_dict(), status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def issues(request):
    if request.method == "GET":
        raw_id = request.GET.get("id")
        if raw_id is not None:
            issue_id, error = _parse_query_id(raw_id)
            if error:
                return error
            record = IssueRecord.objects.filter(pk=issue_id).first()
            if record is None:
                return JsonResponse({"error": "Issue not found"}, status=404)
            return JsonResponse(record.to_entity().to_dict(), status=200)
        status = request.GET.get("status")
        records = IssueRecord.objects.select_related("reporter").order_by("id")
        if status is not None:
            records = records.filter(status=status)
        return JsonResponse(
            [record.to_entity().to_dict() for record in records],
            safe=False,
            status=200,
        )

    if request.method == "POST":
        data, error = _read_json_body(request)
        if error:
            return error
        try:
            issue_id = _require_integer_id(data)
            issue_class = {
                "critical": CriticalIssue,
                "low": LowPriorityIssue,
            }.get(data.get("priority"), Issue)
            issue = issue_class(
                issue_id,
                data.get("title"),
                data.get("description", ""),
                data.get("status"),
                data.get("priority"),
                _require_integer_id(data, "reporter_id"),
            )
            issue.validate()
            if IssueRecord.objects.filter(pk=issue.id).exists():
                return JsonResponse({"error": "Issue ID already exists"}, status=400)
            reporter_record = ReporterRecord.objects.filter(
                pk=issue.reporter_id
            ).first()
            if reporter_record is None:
                return JsonResponse({"error": "Reporter not found"}, status=404)
        except (ValueError, KeyError) as validation_error:
            return JsonResponse({"error": str(validation_error)}, status=400)
        try:
            with transaction.atomic():
                IssueRecord.objects.create(
                    id=issue.id,
                    title=issue.title,
                    description=issue.description,
                    status=issue.status,
                    priority=issue.priority,
                    reporter=reporter_record,
                )
        except IntegrityError:
            return JsonResponse({"error": "Issue ID already exists"}, status=400)

        response_data = issue.to_dict()
        response_data["message"] = issue.describe()
        return JsonResponse(response_data, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)