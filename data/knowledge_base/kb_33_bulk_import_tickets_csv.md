# Bulk Importing Historical Tickets from CSV

- **Category:** Feature Request
- **Tags:** bulk import, migration, csv, zendesk, freshdesk

## Overview & Resolution

Migrating from another helpdesk is supported via Settings > Data > Import CSV. Required columns are `subject`, `description`, `customer_email`, and `created_at` (ISO-8601). Files up to 50,000 rows are processed asynchronously in the background and produce a row-level error log if any field is malformed.
