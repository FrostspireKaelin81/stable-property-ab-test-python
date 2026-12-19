from maintenance_requests import MaintenanceRequest, assign_request, build_reminder


class FakeClient:
    def __init__(self, value):
        self.value = value
        self.calls = []

    def get_user(self, user_id):
        self.calls.append(("user", user_id))
        return {"id": user_id}

    def get_flag_value(self, key, user_id):
        self.calls.append(("flag", key, user_id))
        return {"value": self.value}


def test_reminder_v2_is_stable_for_the_same_user_and_request():
    request = MaintenanceRequest("building-17", "lease-2026.pdf", True, "Leaking kitchen tap")
    first_client = FakeClient("reminder_v2")
    second_client = FakeClient("reminder_v2")

    first = assign_request(request, "tenant-108", "property-reminders", first_client)
    second = assign_request(request, "tenant-108", "property-reminders", second_client)

    assert first.variant == second.variant == "reminder_v2"
    assert build_reminder(first)["inspection_due"] is True
    assert first_client.calls == [("user", "tenant-108"), ("flag", "property-reminders", "tenant-108")]
