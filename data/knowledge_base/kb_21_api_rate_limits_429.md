# Handling 429 Too Many Requests and API Rate Limits

- **Category:** API & Integrations
- **Tags:** rate limit, 429, retry-after, backoff, api

## Overview & Resolution

Standard workspaces allow 120 API requests per minute per key, and Enterprise workspaces allow 600 requests per minute. When exceeded, the API returns HTTP 429 with a 'Retry-After' header. Implement exponential backoff with jitter and batch ticket reads using pagination instead of tight polling loops.
