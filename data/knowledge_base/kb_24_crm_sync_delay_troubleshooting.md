# Troubleshooting HubSpot and Salesforce Sync Delays

- **Category:** API & Integrations
- **Tags:** crm, salesforce, hubspot, sync lag, field mapping

## Overview & Resolution

CRM sync runs every 5 minutes for incremental updates. If specific tickets fail to sync, inspect Settings > Integrations > Sync Logs for field-validation errors such as missing required custom properties or exceeded CRM API quotas. Re-trigger a manual sync after fixing the field mapping.
