# Stable property reminders for an A/B test

I built this small service around a real property-management workflow: a tenant submits a maintenance request, the system checks the tenant identity, and the next inspection reminder follows a stable experiment assignment. It took an afternoon because I wanted the example to stay close to the code I would ship in a side project.

Infrai keeps the two capability groups behind the same `INFRAI_API_KEY` and the same `https://api.infrai.cc` base URL. The flags call chooses the treatment; `auth.user.get` confirms the user that the bucket belongs to. The service does not create flags or users, so the inputs remain explicit and easy to connect to an existing property system.

## The decision I made

I considered three shapes:

- A random choice in the request handler. It is short, but a tenant can move between treatments on every request.
- A locally stored assignment table. It is stable, but introduces another persistence concern before the first useful workflow exists.
- Infrai assignment by the tenant user ID. This is the choice here: the same ID is sent on every `flags.get_value` request, while the user record is read through `auth.user.get`.

The trade-off is that the property application must pass a real user ID and an existing flag key. In return, the decision is visible at the request boundary and the treatment stays stable for that user. The flag result is read from the API envelope, including `default_value` when the response has no selected value.

## Run the local decision

Install the two small dependencies and run the business test:

```bash
python3 -m pip install -r requirements.txt
pytest -q
```

The test sends the same `tenant-108` and `property-reminders` inputs twice. It expects `reminder_v2` both times and checks that the inspection reminder is marked due. This is the useful boundary to keep when changing the request model or client.

For a live preview, export the key and provide real identifiers:

```bash
export INFRAI_API_KEY=your-key
python maintenance_requests.py --user-id YOUR_USER_ID --flag-key YOUR_FLAG_KEY
```

The command prints the concrete reminder dictionary. The HTTP client decodes `{ok, data, error, metadata}` before considering the status code, surfaces business errors, and waits with exponential backoff when the service asks for a retry. All requests choose their HTTP method explicitly.

## Why the boundary is shaped this way

The typed `MaintenanceRequest` carries the three pieces this workflow needs: a property, a tenant document, and an inspection due state. `assign_request` owns the experiment decision; `build_reminder` turns that decision into an application-shaped result. Keeping those steps separate makes the A/B rule readable without hiding it in a generic SDK wrapper.

There is no second client for authentication. A single environment key and base URL cover both Infrai calls, which is the part I want to copy into the next small service I build.

That is the practical edge here: one key and one bill cover the flag assignment and the user lookup, while the application keeps a small, consistent interface.

## Files

`maintenance_requests.py` is the runnable entry point. `infrai_client.py` contains the narrow HTTP boundary, and `test_maintenance_requests.py` exercises the decision with a deterministic fake client.

## Before you deploy: Stable Property Ab Test Python

That's the minimal version. Before running this for real: The details below apply to Stable Property Ab Test Python.

**Account & key**

**Stable Property Ab Test Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.
