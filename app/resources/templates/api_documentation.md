# API Name – API Documentation

**Version:** v1.0  
**Last Updated:** YYYY-MM-DD  
**Base URL:** `https://api.example.com/v1`

---

## Overview

Short description of what this API does and who it is intended for.

---

## Authentication

All requests must include an `Authorization` header with a Bearer token.

```http
Authorization: Bearer <your_api_token>
```

To obtain a token, send a `POST` request to `/auth/token`:

```http
POST /auth/token
Content-Type: application/json

{
  "client_id": "your-client-id",
  "client_secret": "your-client-secret"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## Endpoints

### Resources

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/resources` | List all resources |
| `POST` | `/resources` | Create a new resource |
| `GET` | `/resources/{id}` | Retrieve a resource by ID |
| `PUT` | `/resources/{id}` | Update a resource |
| `DELETE` | `/resources/{id}` | Delete a resource |

### GET `/resources`

Retrieve a paginated list of resources.

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `page` | integer | No | Page number (default: 1) |
| `per_page` | integer | No | Items per page (default: 20, max: 100) |
| `sort` | string | No | Sort field (e.g. `created_at`) |

**Example Request:**

```http
GET /resources?page=1&per_page=10
Authorization: Bearer <token>
```

**Example Response:**

```json
{
  "data": [
    { "id": "abc123", "name": "Resource A", "created_at": "2024-01-15T10:00:00Z" }
  ],
  "meta": { "page": 1, "per_page": 10, "total": 42 }
}
```

---

### POST `/resources`

Create a new resource.

**Request Body:**

```json
{
  "name": "Resource Name",
  "description": "Optional description",
  "tags": ["tag1", "tag2"]
}
```

---

## Error Codes

| HTTP Status | Error Code | Description |
|-------------|------------|-------------|
| `400` | `BAD_REQUEST` | Malformed request or missing required fields |
| `401` | `UNAUTHORIZED` | Missing or invalid authentication token |
| `403` | `FORBIDDEN` | Authenticated but not authorised for this action |
| `404` | `NOT_FOUND` | The requested resource does not exist |
| `409` | `CONFLICT` | Resource already exists |
| `422` | `VALIDATION_ERROR` | Request body failed validation |
| `429` | `RATE_LIMITED` | Too many requests – wait and retry |
| `500` | `INTERNAL_ERROR` | Unexpected server error |

**Error Response Format:**

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "The requested resource was not found.",
    "details": {}
  }
}
```

---

## Rate Limiting

Requests are limited to **100 per minute** per API token. The response headers include:

| Header | Description |
|--------|-------------|
| `X-RateLimit-Limit` | Maximum requests per window |
| `X-RateLimit-Remaining` | Requests remaining in the current window |
| `X-RateLimit-Reset` | Unix timestamp when the window resets |

---

## Code Examples

### Python

```python
import requests

BASE_URL = "https://api.example.com/v1"
TOKEN = "your_api_token"

headers = {"Authorization": f"Bearer {TOKEN}"}

response = requests.get(f"{BASE_URL}/resources", headers=headers, params={"per_page": 5})
response.raise_for_status()
print(response.json())
```

### JavaScript (fetch)

```javascript
const BASE_URL = "https://api.example.com/v1";
const TOKEN = "your_api_token";

const response = await fetch(`${BASE_URL}/resources?per_page=5`, {
  headers: { Authorization: `Bearer ${TOKEN}` },
});
const data = await response.json();
console.log(data);
```

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| v1.0 | YYYY-MM-DD | Initial release |
