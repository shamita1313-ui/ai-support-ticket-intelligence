# Resolving 500 Internal Server Errors or Blank Dashboard Screens

- **Category:** Technical Bug
- **Tags:** 500 error, blank screen, crash, browser console

## Overview & Resolution

If the dashboard loads a blank page or HTTP 500 error, try a hard refresh (Ctrl+Shift+R) and test in an incognito window to rule out stale service workers or ad-blocking extensions. If the error persists, capture the Request ID shown on the error banner along with your browser console log so engineering can trace the failing backend request.
