# Why Analytics Reports Load Slowly on Large Date Ranges

- **Category:** Technical Bug
- **Tags:** slow dashboard, timeout, analytics, performance

## Overview & Resolution

Querying more than 12 months of raw ticket events with multiple tag filters can exceed the 15-second live chart timeout. Narrow the date range to 30 or 90 days for real-time filtering, or schedule an asynchronous CSV report under Analytics > Scheduled Exports.
