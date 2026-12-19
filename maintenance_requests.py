"""Route property-management requests using a stable Infrai flag assignment."""

from dataclasses import dataclass
from typing import Any

from infrai_client import InfraiClient, InfraiError


@dataclass(frozen=True)
class MaintenanceRequest:
    property_id: str
    tenant_document: str
    inspection_due: bool
    description: str


@dataclass(frozen=True)
class Assignment:
    user_id: str
    variant: str
    request: MaintenanceRequest


def assign_request(
    request: MaintenanceRequest,
    user_id: str,
    flag_key: str,
    client: InfraiClient,
) -> Assignment:
    """Return the treatment for a tenant while checking the user identity first."""
    client.get_user(user_id)
    try:
        result = client.get_flag_value(flag_key, user_id)
    except InfraiError as exc:
        raise ValueError(f"experiment assignment rejected: {exc.code}") from exc
    variant = str(result.get("value", result.get("default_value", "control")))
    if variant not in {"control", "reminder_v2"}:
        variant = "control"
    return Assignment(user_id=user_id, variant=variant, request=request)


def build_reminder(assignment: Assignment) -> dict[str, Any]:
    """Create the concrete reminder payload consumed by the local application."""
    request = assignment.request
    return {
        "property_id": request.property_id,
        "document": request.tenant_document,
        "inspection_due": request.inspection_due,
        "variant": assignment.variant,
        "message": (
            "Schedule an inspection and confirm the tenant document."
            if assignment.variant == "reminder_v2"
            else "Review the maintenance request and tenant document."
        ),
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Preview one property request assignment")
    parser.add_argument("--user-id", required=True)
    parser.add_argument("--flag-key", required=True)
    args = parser.parse_args()
    item = MaintenanceRequest("building-17", "lease-2026.pdf", True, "Leaking kitchen tap")
    print(build_reminder(assign_request(item, args.user_id, args.flag_key, InfraiClient())))
