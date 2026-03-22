# OmniScraper OS - API Documentation

## Base URL
```
http://localhost:8001
```

## Authentication
Currently, no authentication is required. All endpoints are public.

## Common Response Formats

### Success Response
All successful responses return JSON data with appropriate HTTP status codes:
- `200 OK` for GET requests
- `201 Created` for POST requests  
- `204 No Content` for DELETE requests

### Error Response
```json
{
  "detail": "Error message describing what went wrong"
}
```

Common HTTP status codes:
- `400 Bad Request` - Invalid request data
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation errors
- `502 Bad Gateway` - External API failures

## Jobs API

### Search Jobs
Search for job listings using SerpApi Google Jobs engine.

```http
GET /api/jobs/search?query={query}&location={location}
```

**Parameters:**
- `query` (required): Job title or keywords (1-500 characters)
- `location` (optional): Location filter (max 200 characters)

**Example Request:**
```http
GET /api/jobs/search?query=python%20developer&location=remote
```

**Example Response:**
```json
[
  {
    "title": "Senior Python Developer",
    "company": "Tech Corp",
    "location": "Remote",
    "salary_range": "$80,000 - $120,000",
    "post_date": "2 days ago",
    "source_url": "https://jobs.example.com/12345"
  }
]
```

### Create Job
Save a job listing manually to the database.

```http
POST /api/jobs/
Content-Type: application/json

{
  "title": "Software Engineer",
  "company": "Example Corp",
  "location": "San Francisco, CA",
  "salary_range": "$90,000 - $130,000",
  "post_date": "1 day ago",
  "source_url": "https://example.com/job/123"
}
```

**Response:**
```json
{
  "id": 1,
  "title": "Software Engineer",
  "company": "Example Corp",
  "location": "San Francisco, CA",
  "salary_range": "$90,000 - $130,000",
  "post_date": "1 day ago",
  "source_url": "https://example.com/job/123",
  "status": "saved",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### List Jobs
Retrieve saved job listings with optional filtering.

```http
GET /api/jobs/?status={status}&skip={skip}&limit={limit}
```

**Parameters:**
- `status` (optional): Filter by status (`saved` or `applied`)
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Maximum records to return (default: 50, max: 200)

### Get Job
Retrieve a single job by ID.

```http
GET /api/jobs/{job_id}
```

### Update Job
Update job fields, typically to mark as applied.

```http
PATCH /api/jobs/{job_id}
Content-Type: application/json

{
  "status": "applied"
}
```

### Delete Job
Remove a saved job listing.

```http
DELETE /api/jobs/{job_id}
```

Returns `204 No Content` on success.

## Notes API

### Create Note
Create a new note, optionally linked to a job.

```http
POST /api/notes/
Content-Type: application/json

{
  "title": "Interview Prep Notes",
  "content": "Technical questions to review...",
  "tags": "interview,technical,python",
  "linked_job_id": 1
}
```

### List Notes
Retrieve notes with optional filtering.

```http
GET /api/notes/?tag={tag}&linked_job_id={job_id}&skip={skip}&limit={limit}
```

**Parameters:**
- `tag` (optional): Filter by tag substring (max 100 characters)
- `linked_job_id` (optional): Filter by linked job ID
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Records per page (default: 50, max: 200)

**Example Response:**
```json
[
  {
    "id": 1,
    "title": "Interview Prep Notes",
    "content": "Technical questions to review...",
    "tags": "interview,technical,python",
    "linked_job_id": 1,
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

### Get Note
Retrieve a single note by ID.

```http
GET /api/notes/{note_id}
```

### Update Note
Update note fields.

```http
PATCH /api/notes/{note_id}
Content-Type: application/json

{
  "content": "Updated content with new information..."
}
```

### Delete Note
Remove a note.

```http
DELETE /api/notes/{note_id}
```

## Todos API

### Create Todo
Create a new todo item.

```http
POST /api/todos/
Content-Type: application/json

{
  "task": "Review API documentation",
  "priority": "high",
  "deadline": "2024-01-20T18:00:00Z"
}
```

**Priority Levels:**
- `low` - Green indicator
- `medium` - Yellow indicator (default)
- `high` - Orange indicator  
- `critical` - Red indicator

### List Todos
Retrieve todo items with filtering options.

```http
GET /api/todos/?include_completed={bool}&priority={priority}&skip={skip}&limit={limit}
```

**Parameters:**
- `include_completed` (optional): Include completed items (default: false)
- `priority` (optional): Filter by priority level
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Records per page (default: 100, max: 500)

**Example Response:**
```json
[
  {
    "id": 1,
    "task": "Review API documentation",
    "priority": "high",
    "deadline": "2024-01-20T18:00:00Z",
    "is_completed": false,
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

### Get Todo
Retrieve a single todo by ID.

```http
GET /api/todos/{todo_id}
```

### Update Todo
Update todo fields.

```http
PATCH /api/todos/{todo_id}
Content-Type: application/json

{
  "task": "Updated task description",
  "priority": "critical"
}
```

### Mark Complete
Mark a todo as completed.

```http
PATCH /api/todos/{todo_id}/complete
```

### Delete Todo
Remove a todo item.

```http
DELETE /api/todos/{todo_id}
```

## Search API

### Web & Video Search
Perform web search via Google Custom Search or video search via YouTube.

```http
GET /api/search/?query={query}&search_type={type}
```

**Parameters:**
- `query` (required): Search terms (1-500 characters)
- `search_type` (optional): `web` (default) or `video`

**Example Requests:**
```http
# Web search
GET /api/search/?query=python%20best%20practices&search_type=web

# Video search  
GET /api/search/?query=python%20tutorial&search_type=video
```

**Example Response:**
```json
{
  "query": "python best practices",
  "total": 10,
  "results": [
    {
      "title": "Python Best Practices Guide",
      "url": "https://example.com/python-guide",
      "snippet": "A comprehensive guide to Python development...",
      "source": "google_cse"
    },
    {
      "title": "Clean Code in Python",
      "url": "https://youtube.com/watch?v=abc123",
      "snippet": "Learn how to write clean, maintainable Python code...",
      "source": "youtube"
    }
  ]
}
```

## Health Check

### Service Status
Check if the API service is running.

```http
GET /health
```

**Response:**
```json
{
  "status": "ok",
  "service": "OmniScraper OS",
  "version": "1.0.0"
}
```

## Error Handling

### Validation Errors (422)
When request data fails Pydantic validation:

```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "ensure this value has at least 1 characters",
      "type": "value_error.any_str.min_length",
      "ctx": {"limit_value": 1}
    }
  ]
}
```

### External API Errors (502)
When external services (SerpApi, Google APIs) fail:

```json
{
  "detail": "SerpApi request failed: API key invalid"
}
```

### Resource Not Found (404)
When requesting a non-existent resource:

```json
{
  "detail": "Job not found"
}
```

## Rate Limits

Currently no rate limits are enforced, but external APIs have their own limits:

- **SerpApi**: 100 searches/month on free plan
- **Google Custom Search**: 100 queries/day on free tier
- **YouTube Data API**: 10,000 quota units/day

## CORS Policy

The API allows cross-origin requests from:
- `http://localhost:3000` (Reflex frontend)
- `http://localhost:8000` (Reflex WebSocket backend)

Additional origins can be configured via the `ALLOWED_ORIGINS` environment variable.

## OpenAPI Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

These interfaces allow testing API endpoints directly from the browser and provide detailed schema information.
