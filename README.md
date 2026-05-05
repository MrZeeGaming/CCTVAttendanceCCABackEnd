# CCTV Attendance CCA Back End

Database foundation for a CCTV facial-recognition attendance system.

## Database

The PostgreSQL schema is in `database/postgresql/schema.sql`.

It includes:

- `people` for students, teachers, and admins
- `cameras` for CCTV stream locations
- `face_templates` for recognition model embeddings
- `recognition_events` for every camera detection/match
- `attendance_sessions` for scheduled attendance windows
- `attendance_records` for finalized per-person attendance
- `audit_logs` for review and privacy-sensitive changes

## Quick Setup

Create a database, then run:

```powershell
psql -d cctv_attendance -f database/postgresql/schema.sql
psql -d cctv_attendance -f database/postgresql/seed.sql
```

Example local database creation:

```powershell
createdb cctv_attendance
```

## Recognition Flow

1. Enroll a person in `people`.
2. Store one or more face embeddings in `face_templates`.
3. Save each CCTV detection in `recognition_events`.
4. For matched detections, call `record_attendance_from_event(event_id)`.
5. The database matches the event to an active `attendance_sessions` time window.
6. The database upserts one row per person and session in `attendance_records`.

For production, keep raw face images and CCTV frames in protected object storage, then store only references in the database.

The full algorithm is documented in `docs/attendance-algorithm.md`.

## Attendance SQL Helpers

After inserting a matched recognition event:

```sql
SELECT record_attendance_from_event('recognition-event-uuid');
```

After a session ends, generate absent records for active students who were not detected:

```sql
SELECT fill_absent_attendance_records('attendance-session-uuid');
```
