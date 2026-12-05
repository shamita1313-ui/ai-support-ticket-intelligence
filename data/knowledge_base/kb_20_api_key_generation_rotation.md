# Creating and Rotating REST API Keys Safely

- **Category:** API & Integrations
- **Tags:** api key, bearer token, rotation, authentication

## Overview & Resolution

Generate scoped API keys under Settings > Developer > API Keys. Each key is shown only once at creation. To rotate keys with zero downtime, create a new key, update your production environment variables, verify 200 OK responses, and only then revoke the legacy key.
