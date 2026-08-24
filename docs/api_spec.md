# AquaLog — API Spec

## Overview

- **Framework:** FastAPI (Python)
- **Base URL:** `/api/v1`
- **Data format:** JSON
- **Auth:** None for MVP. A single default user is hardcoded. Endpoints are structured to accept auth headers in the future without breaking changes.

---

## Conventions

### Standard Response Envelope

All endpoints return a consistent envelope:

```json
{
  "data": { ... },
  "error": null
}
```

On error:

```json
{
  "data": null,
  "error": {
    "code": "NOT_FOUND",
    "message": "Tank not found"
  }
}
```

### Common Error Codes

| Code              | HTTP Status | Meaning                              |
|-------------------|-------------|--------------------------------------|
| `NOT_FOUND`       | 404         | Resource does not exist              |
| `VALIDATION_ERROR`| 422         | Invalid request body or params       |
| `CONFLICT`        | 409         | Duplicate or constraint violation    |
| `SERVER_ERROR`    | 500         | Unhandled internal error             |

### Timestamps

All timestamps are ISO 8601 UTC strings: `"2025-06-24T14:30:00Z"`

`recorded_at` / `performed_at` / `completed_at` are user-supplied (when the event actually happened). `created_at` / `updated_at` are server-set.

### Soft Deletes

Tanks and recurring tasks use soft deletes (`is_active = false`). All other resources are hard-deleted.

### List Endpoints

List endpoints support optional query params:
- `limit` (int, default 100) — max records to return
- `offset` (int, default 0) — for pagination

---

## Resources

---

### Tanks

#### `GET /tanks`
List all active tanks for the current user.

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "name": "55g Display",
    "volume_gallons": 55,
    "tank_role": "display",
    "type": "freshwater",
    "setup_date": "2024-01-15",
    "notes": "Planted display with CO2",
    "is_active": true,
    "parent_tank_id": null,
    "children": [
      {
        "id": "uuid",
        "name": "20g Sump",
        "tank_role": "sump",
        "volume_gallons": 20
      }
    ],
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z"
  }
]
```

#### `GET /tanks/{tank_id}`
Get a single tank with its children (sump, refugium, etc.).

**Response `data`:** Same shape as single item above.

#### `POST /tanks`
Create a new tank.

**Request body:**
```json
{
  "name": "55g Display",
  "volume_gallons": 55,
  "tank_role": "display",
  "type": "freshwater",
  "setup_date": "2024-01-15",
  "parent_tank_id": null,
  "notes": "Planted display with CO2"
}
```

**Response `data`:** Created tank object.

> On creation, default `parameter_thresholds` are seeded for the tank based on its `type`.

#### `PATCH /tanks/{tank_id}`
Update a tank. All fields optional.

**Request body:** Any subset of POST fields.

**Response `data`:** Updated tank object.

#### `DELETE /tanks/{tank_id}`
Soft-delete a tank (`is_active = false`). Child tanks are also soft-deleted.

**Response `data`:** `{ "id": "uuid" }`

---

### Parameter Readings

#### `GET /tanks/{tank_id}/parameters`
List parameter readings for a tank. Supports filtering.

**Query params:**
- `parameter_type` — filter by type (e.g. `ph`, `nitrate`)
- `from` — ISO date string, inclusive
- `to` — ISO date string, inclusive

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "tank_id": "uuid",
    "parameter_type": "ph",
    "value": 7.2,
    "unit": "pH",
    "notes": "After water change",
    "recorded_at": "2025-06-24T08:00:00Z",
    "created_at": "2025-06-24T08:01:00Z"
  }
]
```

#### `POST /tanks/{tank_id}/parameters`
Log one or more parameter readings. Accepts a batch so a full test session can be submitted in one request.

**Request body:**
```json
{
  "readings": [
    {
      "parameter_type": "ph",
      "value": 7.2,
      "unit": "pH",
      "recorded_at": "2025-06-24T08:00:00Z",
      "notes": "After water change"
    },
    {
      "parameter_type": "nitrate",
      "value": 10,
      "unit": "ppm",
      "recorded_at": "2025-06-24T08:00:00Z",
      "notes": null
    }
  ]
}
```

**Response `data`:** Array of created reading objects.

#### `DELETE /parameters/{reading_id}`
Hard-delete a single reading (data entry correction).

**Response `data`:** `{ "id": "uuid" }`

---

### Parameter Thresholds

#### `GET /tanks/{tank_id}/thresholds`
List all configured thresholds for a tank.

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "tank_id": "uuid",
    "parameter_type": "ammonia",
    "min_value": null,
    "max_value": 0.25,
    "severity": "danger",
    "created_at": "...",
    "updated_at": "..."
  }
]
```

#### `POST /tanks/{tank_id}/thresholds`
Create a threshold. One threshold per `parameter_type` per tank (enforced — use PATCH to update an existing one).

**Request body:**
```json
{
  "parameter_type": "nitrate",
  "min_value": null,
  "max_value": 20,
  "severity": "warning"
}
```

**Response `data`:** Created threshold object.

#### `PATCH /thresholds/{threshold_id}`
Update an existing threshold.

**Request body:** Any subset of `min_value`, `max_value`, `severity`.

**Response `data`:** Updated threshold object.

#### `DELETE /thresholds/{threshold_id}`
Delete a threshold.

**Response `data`:** `{ "id": "uuid" }`

---

### Alerts

Alerts are derived — not stored. This endpoint compares the most recent reading for each parameter type against the configured thresholds and returns any violations.

#### `GET /tanks/{tank_id}/alerts`
Get current active alerts for a tank.

**Response `data`:**
```json
[
  {
    "parameter_type": "nitrate",
    "current_value": 30,
    "unit": "ppm",
    "threshold_max": 20,
    "threshold_min": null,
    "severity": "warning",
    "recorded_at": "2025-06-24T08:00:00Z",
    "message": "Nitrate is above safe range (30 ppm, max 20 ppm)"
  }
]
```

An empty array means all parameters are within range.

---

### Livestock

#### `GET /tanks/{tank_id}/livestock`
List active livestock for a tank.

**Query params:**
- `status` — `active` (default), `removed`, or `all`
- `category` — filter by category

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "tank_id": "uuid",
    "common_name": "Cardinal Tetra",
    "species_name": "Paracheirodon axelrodi",
    "quantity": 12,
    "category": "fish",
    "added_date": "2025-06-01",
    "notes": null,
    "status": "active",
    "created_at": "...",
    "updated_at": "..."
  }
]
```

#### `POST /tanks/{tank_id}/livestock`
Add livestock to a tank.

**Request body:**
```json
{
  "common_name": "Cardinal Tetra",
  "species_name": "Paracheirodon axelrodi",
  "quantity": 12,
  "category": "fish",
  "added_date": "2025-06-01",
  "notes": null
}
```

**Response `data`:** Created livestock object.

#### `PATCH /livestock/{livestock_id}`
Update a livestock entry. Use to update quantity, mark as removed, or correct details.

**Request body:** Any subset of livestock fields. Setting `status: "removed"` marks the fish as no longer in the tank.

**Response `data`:** Updated livestock object.

#### `DELETE /livestock/{livestock_id}`
Hard-delete a livestock entry (data entry error correction only).

**Response `data`:** `{ "id": "uuid" }`

---

### Stocking Queue

#### `GET /tanks/{tank_id}/stocking-queue`
List stocking queue entries.

**Query params:**
- `status` — `pending` (default), `added`, `cancelled`, or `all`

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "tank_id": "uuid",
    "common_name": "Apistogramma",
    "species_name": "Apistogramma cacatuoides",
    "quantity": 1,
    "category": "fish",
    "planned_date": "2025-08-01",
    "notes": "Add after tetras are established",
    "status": "pending",
    "created_at": "...",
    "updated_at": "..."
  }
]
```

#### `POST /tanks/{tank_id}/stocking-queue`
Add an entry to the stocking queue.

**Request body:**
```json
{
  "common_name": "Apistogramma",
  "species_name": "Apistogramma cacatuoides",
  "quantity": 1,
  "category": "fish",
  "planned_date": "2025-08-01",
  "notes": "Add after tetras are established"
}
```

**Response `data`:** Created queue entry object.

#### `PATCH /stocking-queue/{entry_id}`
Update a queue entry. Setting `status: "added"` promotes it — the caller is responsible for separately creating the corresponding livestock entry.

**Request body:** Any subset of queue entry fields.

**Response `data`:** Updated queue entry object.

#### `DELETE /stocking-queue/{entry_id}`
Hard-delete a queue entry.

**Response `data`:** `{ "id": "uuid" }`

---

### Maintenance Logs

#### `GET /tanks/{tank_id}/maintenance`
List maintenance logs for a tank. Logs for a display tank include logs for all its child tanks (sump, etc.).

**Query params:**
- `from` — ISO date string, inclusive
- `to` — ISO date string, inclusive
- `type` — filter by maintenance type

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "tank_id": "uuid",
    "type": "water_change",
    "description": "Weekly water change",
    "volume_gallons": 15,
    "notes": "Dosed with Prime",
    "performed_at": "2025-06-24T09:00:00Z",
    "created_at": "..."
  }
]
```

#### `POST /tanks/{tank_id}/maintenance`
Log a maintenance event.

**Request body:**
```json
{
  "type": "water_change",
  "description": "Weekly water change",
  "volume_gallons": 15,
  "performed_at": "2025-06-24T09:00:00Z",
  "notes": "Dosed with Prime"
}
```

**Response `data`:** Created log entry object.

#### `DELETE /maintenance/{log_id}`
Hard-delete a maintenance log entry.

**Response `data`:** `{ "id": "uuid" }`

---

### Recurring Tasks

#### `GET /tasks`
List all recurring tasks for the current user.

**Query params:**
- `tank_id` — filter to a specific tank (omit for all tasks including non-tank tasks)
- `is_active` — `true` (default), `false`, or `all`
- `due_before` — ISO date string; returns tasks with `next_due_at` before this date (useful for "due today" queries)

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "user_id": "uuid",
    "tank_id": null,
    "name": "Give dog heartworm medication",
    "description": "Monthly Heartgard dose",
    "frequency_unit": "monthly",
    "frequency_value": 1,
    "last_completed_at": "2025-05-24T00:00:00Z",
    "next_due_at": "2025-06-24T00:00:00Z",
    "is_active": true,
    "created_at": "...",
    "updated_at": "..."
  }
]
```

#### `POST /tasks`
Create a recurring task.

**Request body:**
```json
{
  "tank_id": null,
  "name": "Give dog heartworm medication",
  "description": "Monthly Heartgard dose",
  "frequency_unit": "monthly",
  "frequency_value": 1
}
```

**Response `data`:** Created task object. `next_due_at` is set to `now` on creation (immediately due).

#### `PATCH /tasks/{task_id}`
Update a task.

**Request body:** Any subset of task fields.

**Response `data`:** Updated task object.

#### `DELETE /tasks/{task_id}`
Soft-delete a task (`is_active = false`).

**Response `data`:** `{ "id": "uuid" }`

#### `POST /tasks/{task_id}/complete`
Mark a task as completed. Creates a `task_completions` record and recomputes `next_due_at` on the task.

**Request body:**
```json
{
  "completed_at": "2025-06-24T10:00:00Z",
  "notes": null
}
```

**Response `data`:**
```json
{
  "completion": {
    "id": "uuid",
    "task_id": "uuid",
    "completed_at": "2025-06-24T10:00:00Z",
    "notes": null,
    "created_at": "..."
  },
  "task": {
    "id": "uuid",
    "next_due_at": "2025-07-24T10:00:00Z",
    ...
  }
}
```

---

### Task Completions

#### `GET /tasks/{task_id}/completions`
List completion history for a task, most recent first.

**Response `data`:**
```json
[
  {
    "id": "uuid",
    "task_id": "uuid",
    "completed_at": "2025-06-24T10:00:00Z",
    "notes": null,
    "created_at": "..."
  }
]
```

---

## `next_due_at` Computation

When a task is completed, `next_due_at` is recalculated from `completed_at`:

| `frequency_unit` | `frequency_value` | Example result                        |
|------------------|-------------------|---------------------------------------|
| `daily`          | 1                 | `completed_at + 1 day`                |
| `weekly`         | 2                 | `completed_at + 14 days`              |
| `monthly`        | 1                 | `completed_at + 1 calendar month`     |
| `days`           | 30                | `completed_at + 30 days`              |

`monthly` uses calendar month arithmetic (e.g. Jan 31 + 1 month = Feb 28/29), not a fixed 30-day offset.

---

## Post-MVP Endpoints (out of scope)

- `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`
- `GET /tanks/{tank_id}/parameters/summary` — aggregated stats per parameter
- `POST /livestock/{id}/photo` — upload a photo for disease diagnosis
- `GET /tanks/{tank_id}/compatibility` — AI-powered stocking compatibility check
- `GET /tanks/{tank_id}/dashboard` — composite endpoint returning alerts + due tasks + recent activity in one call
