# AquaLog — Data Model Spec

## Overview

All tables include `user_id` and multi-tank support in the schema from day one, even though the MVP targets a single user and single display tank (+ sump). This avoids a painful migration when multi-user/multi-tank support is added later.

MVP defaults: one hardcoded user, one display tank with an optional attached sump.

---

## Tables

### `users`

Stubbed for MVP — a single default user record is seeded at startup. Auth (login, registration, sessions) is deferred to post-MVP.

| Column          | Type         | Notes                        |
|-----------------|--------------|------------------------------|
| id              | UUID / PK    |                              |
| email           | VARCHAR      | Unique                       |
| display_name    | VARCHAR      |                              |
| password_hash   | VARCHAR      | Unused in MVP                |
| created_at      | TIMESTAMP    |                              |
| updated_at      | TIMESTAMP    |                              |

---

### `tanks`

Supports multi-tank setups via `tank_role` and `parent_tank_id`. A sump is a child of its display tank. The MVP user has one display tank and one sump.

In the UI, sumps (and other child tanks) appear as subordinate components on their parent's dashboard — maintenance and tasks for the display and its sump are grouped together.

| Column          | Type         | Notes                                                              |
|-----------------|--------------|--------------------------------------------------------------------|
| id              | UUID / PK    |                                                                    |
| user_id         | UUID / FK    | → users.id                                                         |
| parent_tank_id  | UUID / FK    | → tanks.id, nullable. Set on sump/refugium to link to display tank |
| name            | VARCHAR      | e.g. "55g Display", "20g Sump"                                     |
| volume_gallons  | DECIMAL      |                                                                    |
| tank_role       | ENUM         | `display`, `sump`, `refugium`, `quarantine`, `standalone`          |
| type            | ENUM         | `freshwater`, `saltwater`, `brackish`                              |
| setup_date      | DATE         |                                                                    |
| notes           | TEXT         | Freeform equipment notes, setup details, etc.                      |
| is_active       | BOOLEAN      | Soft delete / archive                                              |
| created_at      | TIMESTAMP    |                                                                    |
| updated_at      | TIMESTAMP    |                                                                    |

---

### `parameter_readings`

One row per parameter per reading event. This allows independent querying and charting per parameter type without unpivoting rows.

Parameters are typically logged against the display tank (water circulates system-wide), but can be logged against any tank.

| Column           | Type      | Notes                                                              |
|------------------|-----------|--------------------------------------------------------------------|
| id               | UUID / PK |                                                                    |
| tank_id          | UUID / FK | → tanks.id                                                         |
| parameter_type   | ENUM      | `ph`, `ammonia`, `nitrite`, `nitrate`, `gh`, `kh`, `temp`, `tds`  |
| value            | DECIMAL   |                                                                    |
| unit             | VARCHAR   | e.g. `ppm`, `°F`, `°C`, `dGH`, `dKH`                             |
| notes            | TEXT      | Nullable                                                           |
| recorded_at      | TIMESTAMP | When the reading was taken (user-specified, not insert time)       |
| created_at       | TIMESTAMP |                                                                    |

---

### `parameter_thresholds`

Configurable safe ranges per parameter per tank. Drives the rule-based alert system on the dashboard. A reading outside min/max triggers an alert at the configured severity.

| Column           | Type      | Notes                                  |
|------------------|-----------|----------------------------------------|
| id               | UUID / PK |                                        |
| tank_id          | UUID / FK | → tanks.id                             |
| parameter_type   | ENUM      | Same enum as parameter_readings        |
| min_value        | DECIMAL   | Nullable — omit if no lower bound      |
| max_value        | DECIMAL   | Nullable — omit if no upper bound      |
| severity         | ENUM      | `warning`, `danger`                    |
| created_at       | TIMESTAMP |                                        |
| updated_at       | TIMESTAMP |                                        |

Default thresholds are seeded on tank creation based on tank type (e.g. standard freshwater safe ranges).

---

### `livestock`

Current inhabitants of a tank. Only applies to display tanks in practice.

| Column        | Type      | Notes                                              |
|---------------|-----------|----------------------------------------------------|
| id            | UUID / PK |                                                    |
| tank_id       | UUID / FK | → tanks.id                                         |
| common_name   | VARCHAR   | e.g. "Cardinal Tetra"                              |
| species_name  | VARCHAR   | Nullable. e.g. "Paracheirodon axelrodi"            |
| quantity      | INTEGER   |                                                    |
| category      | ENUM      | `fish`, `invertebrate`, `plant`, `snail`, `other`  |
| added_date    | DATE      |                                                    |
| notes         | TEXT      | Nullable                                           |
| status        | ENUM      | `active`, `removed`                                |
| created_at    | TIMESTAMP |                                                    |
| updated_at    | TIMESTAMP |                                                    |

---

### `stocking_queue`

Planned future additions. Status transitions to `added` when the fish is moved to `livestock`, or `cancelled` if plans change.

| Column        | Type      | Notes                                              |
|---------------|-----------|----------------------------------------------------|
| id            | UUID / PK |                                                    |
| tank_id       | UUID / FK | → tanks.id                                         |
| common_name   | VARCHAR   |                                                    |
| species_name  | VARCHAR   | Nullable                                           |
| quantity      | INTEGER   |                                                    |
| category      | ENUM      | Same enum as livestock                             |
| planned_date  | DATE      | Nullable — target add date                         |
| notes         | TEXT      | Nullable                                           |
| status        | ENUM      | `pending`, `added`, `cancelled`                    |
| created_at    | TIMESTAMP |                                                    |
| updated_at    | TIMESTAMP |                                                    |

---

### `maintenance_logs`

Ad-hoc log of anything done to a tank. Can be logged against any tank in a system (display or sump). On the UI, logs for a display tank and its children are shown together.

| Column          | Type      | Notes                                                                  |
|-----------------|-----------|------------------------------------------------------------------------|
| id              | UUID / PK |                                                                        |
| tank_id         | UUID / FK | → tanks.id                                                             |
| type            | ENUM      | `water_change`, `fert_dose`, `filter_clean`, `trim`, `other`           |
| description     | VARCHAR   |                                                                        |
| volume_gallons  | DECIMAL   | Nullable — relevant for water changes                                  |
| notes           | TEXT      | Nullable                                                               |
| performed_at    | TIMESTAMP | User-specified time of the action                                      |
| created_at      | TIMESTAMP |                                                                        |

---

### `recurring_tasks`

Scheduled repeating tasks. `tank_id` is nullable so tasks can be tank-specific (e.g. "clean filter socks") or general (e.g. "give dog monthly heartworm meds").

`next_due_at` is computed and stored rather than derived on every query, simplifying "what's due today" lookups.

| Column           | Type      | Notes                                                          |
|------------------|-----------|----------------------------------------------------------------|
| id               | UUID / PK |                                                                |
| user_id          | UUID / FK | → users.id                                                     |
| tank_id          | UUID / FK | → tanks.id, nullable                                           |
| name             | VARCHAR   |                                                                |
| description      | TEXT      | Nullable                                                       |
| frequency_unit   | ENUM      | `daily`, `weekly`, `monthly`, `days`                           |
| frequency_value  | INTEGER   | e.g. `1` (weekly) or `30` (every 30 days)                      |
| last_completed_at| TIMESTAMP | Nullable — null if never completed                             |
| next_due_at      | TIMESTAMP | Recomputed on each task completion                             |
| is_active        | BOOLEAN   |                                                                |
| created_at       | TIMESTAMP |                                                                |
| updated_at       | TIMESTAMP |                                                                |

---

### `task_completions`

Append-only history of every recurring task completion.

| Column        | Type      | Notes              |
|---------------|-----------|--------------------|
| id            | UUID / PK |                    |
| task_id       | UUID / FK | → recurring_tasks.id |
| completed_at  | TIMESTAMP |                    |
| notes         | TEXT      | Nullable           |
| created_at    | TIMESTAMP |                    |

---

## Key Design Decisions

**One row per parameter reading** — parameter_readings stores one row per parameter type per session rather than one row per test session. This makes per-parameter queries and charts straightforward without unpivoting.

**Stored `next_due_at`** — recurring_tasks stores a computed `next_due_at` timestamp that is updated on each completion, rather than deriving it on every read. Simplifies querying overdue/upcoming tasks.

**Separate livestock and stocking_queue tables** — different fields, different lifecycles. A stocking_queue entry transitions to `added` when the fish is moved to livestock (creating a new livestock row).

**`parent_tank_id` for tank hierarchy** — sump, refugium, and other satellite tanks reference their parent display tank. The UI groups them together. Parameter readings are logged at the display tank level (water is shared); maintenance logs can target any tank in the system.

**user_id on every table** — present from day one even though MVP has a single hardcoded user. When auth is added, the data model requires no migration — only API middleware and a login UI need to be built.

---

## Post-MVP (out of scope)

- Fish/plant compatibility checking
- Photo upload and disease diagnosis (PyTorch computer vision)
- Natural language AI chat interface
- Hardware / automation integrations
- Community and sharing features
- Mobile app
