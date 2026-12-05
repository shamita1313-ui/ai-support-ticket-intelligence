# Verifying Webhook Signatures and Automatic Retries

- **Category:** API & Integrations
- **Tags:** webhooks, hmac, sha256, signature, retries

## Overview & Resolution

Every webhook includes an 'X-SupportFlow-Signature' header computed as HMAC-SHA256 over the raw request body using your webhook secret. Verify the signature against the raw payload before JSON parsing. Failed deliveries (non-2xx or timeout >5s) retry automatically with exponential backoff up to 6 times over 24 hours.
