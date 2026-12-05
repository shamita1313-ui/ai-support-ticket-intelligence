# Fixing 401 Unauthorized and Expired OAuth2 Access Tokens

- **Category:** API & Integrations
- **Tags:** oauth2, 401 unauthorized, refresh token, scopes

## Overview & Resolution

OAuth2 access tokens expire after 3600 seconds (1 hour). Use your long-lived refresh token against `/oauth/token` to obtain a fresh access token before expiry. If refresh fails with `invalid_grant`, the user revoked consent or the refresh token was already rotated; prompt the user to re-authenticate.
