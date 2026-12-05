"""Seed sample knowledge base articles and SQLite support ticket records."""

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import func, select

from app.config import settings
from app.db.database import SessionLocal, init_db
from app.db.models import AuditLog, DraftReply, Ticket


KB_ARTICLES: list[dict[str, str]] = [
    # --- Billing & Payments (7) ---
    {
        "filename": "kb_01_failed_card_payment.md",
        "title": "Troubleshooting Failed Credit Card Payments",
        "category": "Billing & Payments",
        "tags": "billing, card declined, payment failed, 3d secure",
        "body": (
            "If a renewal or upgrade payment fails, verify the card expiration date, CVV, and billing ZIP code under "
            "Settings > Billing > Payment Methods. Many banks block recurring SaaS charges until 3D Secure verification "
            "is approved in the cardholder's banking app. After updating the card, click 'Retry Payment' to restore "
            "full workspace access immediately without losing existing data."
        ),
    },
    {
        "filename": "kb_02_duplicate_charge_refund.md",
        "title": "Duplicate Charge Investigation and Refund Policy",
        "category": "Billing & Payments",
        "tags": "refund, duplicate charge, double billed, invoice",
        "body": (
            "A temporary authorization hold can appear alongside a settled charge for 24-48 hours before expiring "
            "automatically. If two settled invoices with different invoice numbers appear on your statement, submit the "
            "transaction dates and last four digits of the card. Confirmed duplicate charges are refunded in full within "
            "5-7 business days to the original payment method."
        ),
    },
    {
        "filename": "kb_03_download_invoices_receipts.md",
        "title": "Downloading Past Invoices and Tax Receipts",
        "category": "Billing & Payments",
        "tags": "invoice, receipt, pdf, accounting, vat",
        "body": (
            "Workspace Owners and Billing Admins can download PDF invoices from Settings > Billing > Invoice History. "
            "To include a company name, VAT/GST ID, or purchase order number on future invoices, update the Billing "
            "Details section before the next renewal date. Contact billing support if an already-issued invoice needs "
            "a legal address correction."
        ),
    },
    {
        "filename": "kb_04_upgrade_downgrade_plan.md",
        "title": "Upgrading or Downgrading Subscription Plans",
        "category": "Billing & Payments",
        "tags": "upgrade, downgrade, plan change, seats, proration",
        "body": (
            "Plan upgrades take effect immediately and charge a prorated amount for the remainder of the current billing "
            "cycle. Downgrades are scheduled for the end of the current cycle so you retain paid features until renewal. "
            "Before downgrading, confirm your active team seats and automations fit within the target tier limits."
        ),
    },
    {
        "filename": "kb_05_annual_monthly_proration.md",
        "title": "Switching Between Monthly and Annual Billing",
        "category": "Billing & Payments",
        "tags": "annual billing, monthly billing, proration, discount",
        "body": (
            "Switching from monthly to annual billing applies a 20% annual discount and credits any unused days from "
            "your current monthly cycle toward the annual invoice. Switching from annual back to monthly takes effect "
            "at the end of your annual term; partial-year cash refunds are not issued for mid-term switches."
        ),
    },
    {
        "filename": "kb_06_cancel_subscription_retention.md",
        "title": "Canceling a Subscription and Data Retention Window",
        "category": "Billing & Payments",
        "tags": "cancel, subscription, retention, export data",
        "body": (
            "You can cancel your subscription anytime under Settings > Billing > Manage Plan. Access remains active "
            "until the end of the paid period, after which the workspace enters read-only mode for 30 days so you can "
            "export tickets and reports. Data is permanently purged 60 days after expiration unless reactivated."
        ),
    },
    {
        "filename": "kb_07_purchase_order_ach_wire.md",
        "title": "Paying via ACH, Wire Transfer, or Purchase Order",
        "category": "Billing & Payments",
        "tags": "ach, wire, purchase order, enterprise billing, net 30",
        "body": (
            "Annual Enterprise plans over $2,500 qualify for Net-30 invoicing via ACH or wire transfer. To enable "
            "invoice billing, send your signed order form and accounts-payable contact email to the Billing Support "
            "team. Wire payments typically clear within 2-3 business days; include the invoice ID in the memo field."
        ),
    },
    # --- Account & Login (6) ---
    {
        "filename": "kb_08_password_reset_not_arriving.md",
        "title": "Password Reset Email Not Arriving",
        "category": "Account & Login",
        "tags": "password reset, email missing, spam, login",
        "body": (
            "If a password reset email does not arrive within 5 minutes, check spam/junk folders and confirm no typo "
            "exists in the email address. Corporate email gateways sometimes quarantine automated links; ask IT to "
            "allowlist no-reply@supportflow.example. Accounts created via Google or Microsoft SSO do not use local passwords."
        ),
    },
    {
        "filename": "kb_09_two_factor_auth_lockout.md",
        "title": "Recovering Access When Locked Out of Two-Factor Authentication",
        "category": "Account & Login",
        "tags": "2fa, mfa, authenticator, recovery code, locked out",
        "body": (
            "If you lost access to your authenticator app, use one of the 10 single-use recovery codes saved during "
            "2FA setup. If no recovery codes remain, an Organization Admin can temporarily reset 2FA from Settings > "
            "Team Members. Solo workspace owners must verify identity via billing receipt and email ownership."
        ),
    },
    {
        "filename": "kb_10_sso_saml_configuration.md",
        "title": "Troubleshooting SAML SSO Login Errors",
        "category": "Account & Login",
        "tags": "sso, saml, okta, azure ad, acs url",
        "body": (
            "Common SAML errors such as 'Invalid NameID' or 'Assertion Expired' occur when the Identity Provider's "
            "ACS URL, Entity ID, or system clock drifts out of sync. Confirm the NameID format is set to EmailAddress "
            "and re-upload the latest X.509 certificate under Settings > Security > Single Sign-On before testing."
        ),
    },
    {
        "filename": "kb_11_change_account_email.md",
        "title": "Changing Your Account Email Address",
        "category": "Account & Login",
        "tags": "email change, profile, verification",
        "body": (
            "To update your login email, go to Profile > Account Email, enter the new address, and confirm via the "
            "verification link sent to both the old and new addresses. If your organization enforces SAML SSO, email "
            "changes must be performed in your corporate identity directory instead of the profile page."
        ),
    },
    {
        "filename": "kb_12_team_roles_permissions.md",
        "title": "Inviting Team Members and Managing Roles",
        "category": "Account & Login",
        "tags": "roles, permissions, invite, admin, agent",
        "body": (
            "Workspace Owners can invite teammates under Settings > Team and assign Owner, Admin, Support Agent, or "
            "Viewer roles. Pending invitations expire after 7 days and can be resent with one click. Removing a user "
            "immediately revokes active tokens while preserving their historical audit trail and ticket comments."
        ),
    },
    {
        "filename": "kb_13_account_locked_failed_attempts.md",
        "title": "Account Temporarily Locked After Failed Login Attempts",
        "category": "Account & Login",
        "tags": "locked account, brute force, login attempts, cooldown",
        "body": (
            "After 5 consecutive incorrect password attempts, accounts are automatically locked for 15 minutes to "
            "prevent credential stuffing. Wait for the cooldown timer to expire or reset your password immediately "
            "using the 'Forgot Password' link. Persistent lockouts may indicate an outdated password manager entry."
        ),
    },
    # --- Technical Bug (6) ---
    {
        "filename": "kb_14_dashboard_500_blank_screen.md",
        "title": "Resolving 500 Internal Server Errors or Blank Dashboard Screens",
        "category": "Technical Bug",
        "tags": "500 error, blank screen, crash, browser console",
        "body": (
            "If the dashboard loads a blank page or HTTP 500 error, try a hard refresh (Ctrl+Shift+R) and test in an "
            "incognito window to rule out stale service workers or ad-blocking extensions. If the error persists, "
            "capture the Request ID shown on the error banner along with your browser console log so engineering can "
            "trace the failing backend request."
        ),
    },
    {
        "filename": "kb_15_file_upload_timeout_limits.md",
        "title": "Attachment Upload Timeouts and Supported File Limits",
        "category": "Technical Bug",
        "tags": "upload failed, attachment, file size, timeout",
        "body": (
            "Individual ticket attachments support up to 25 MB per file across PNG, JPG, PDF, CSV, TXT, and LOG "
            "formats. Executable files (.exe, .bat, .sh) are blocked for security. If uploads time out on large files, "
            "compress logs into a .zip archive or upload over a stable wired connection."
        ),
    },
    {
        "filename": "kb_16_csv_export_encoding_issues.md",
        "title": "Fixing Garbled Characters in Exported CSV Reports",
        "category": "Technical Bug",
        "tags": "csv export, utf-8, excel, encoding, special characters",
        "body": (
            "Ticket exports use UTF-8 encoding. Opening a UTF-8 CSV directly by double-clicking in older Excel "
            "versions can misrender accented or non-Latin characters. Use Excel's Data > From Text/CSV wizard and "
            "select '65001: Unicode (UTF-8)' as the file origin, or export directly as XLSX."
        ),
    },
    {
        "filename": "kb_17_browser_cache_session_conflict.md",
        "title": "Clearing Corrupted Browser Cache and Session Cookies",
        "category": "Technical Bug",
        "tags": "cache, cookies, redirect loop, login loop",
        "body": (
            "Infinite login redirects or missing UI buttons after a product update are typically caused by cached "
            "JavaScript bundles or stale cookies. Clear site data for app.supportflow.example in your browser DevTools "
            "or settings, close all open tabs, and sign back in."
        ),
    },
    {
        "filename": "kb_18_slow_analytics_loading.md",
        "title": "Why Analytics Reports Load Slowly on Large Date Ranges",
        "category": "Technical Bug",
        "tags": "slow dashboard, timeout, analytics, performance",
        "body": (
            "Querying more than 12 months of raw ticket events with multiple tag filters can exceed the 15-second live "
            "chart timeout. Narrow the date range to 30 or 90 days for real-time filtering, or schedule an asynchronous "
            "CSV report under Analytics > Scheduled Exports."
        ),
    },
    {
        "filename": "kb_19_email_notification_delays.md",
        "title": "Investigating Delayed or Missing Ticket Notification Emails",
        "category": "Technical Bug",
        "tags": "notifications, email delay, alerts, smtp",
        "body": (
            "First check Profile > Notifications to ensure email alerts are enabled for ticket assignments and replies. "
            "If alerts are delayed by more than 10 minutes, check whether your organization routes inbound mail through "
            "a third-party security scanner. Share the affected ticket ID and timestamp so we can inspect SMTP logs."
        ),
    },
    # --- API & Integrations (6) ---
    {
        "filename": "kb_20_api_key_generation_rotation.md",
        "title": "Creating and Rotating REST API Keys Safely",
        "category": "API & Integrations",
        "tags": "api key, bearer token, rotation, authentication",
        "body": (
            "Generate scoped API keys under Settings > Developer > API Keys. Each key is shown only once at creation. "
            "To rotate keys with zero downtime, create a new key, update your production environment variables, verify "
            "200 OK responses, and only then revoke the legacy key."
        ),
    },
    {
        "filename": "kb_21_api_rate_limits_429.md",
        "title": "Handling 429 Too Many Requests and API Rate Limits",
        "category": "API & Integrations",
        "tags": "rate limit, 429, retry-after, backoff, api",
        "body": (
            "Standard workspaces allow 120 API requests per minute per key, and Enterprise workspaces allow 600 "
            "requests per minute. When exceeded, the API returns HTTP 429 with a 'Retry-After' header. Implement "
            "exponential backoff with jitter and batch ticket reads using pagination instead of tight polling loops."
        ),
    },
    {
        "filename": "kb_22_webhook_signature_retries.md",
        "title": "Verifying Webhook Signatures and Automatic Retries",
        "category": "API & Integrations",
        "tags": "webhooks, hmac, sha256, signature, retries",
        "body": (
            "Every webhook includes an 'X-SupportFlow-Signature' header computed as HMAC-SHA256 over the raw request "
            "body using your webhook secret. Verify the signature against the raw payload before JSON parsing. Failed "
            "deliveries (non-2xx or timeout >5s) retry automatically with exponential backoff up to 6 times over 24 hours."
        ),
    },
    {
        "filename": "kb_23_slack_integration_disconnected.md",
        "title": "Reconnecting a Disconnected Slack Workspace Integration",
        "category": "API & Integrations",
        "tags": "slack, integration, bot token, channel notifications",
        "body": (
            "Slack notifications stop if the authorizing user leaves the Slack workspace or revokes app permissions. "
            "Re-authorize under Settings > Integrations > Slack using a Slack Workspace Admin account, then re-map "
            "each support queue to its target channel and send a test alert."
        ),
    },
    {
        "filename": "kb_24_crm_sync_delay_troubleshooting.md",
        "title": "Troubleshooting HubSpot and Salesforce Sync Delays",
        "category": "API & Integrations",
        "tags": "crm, salesforce, hubspot, sync lag, field mapping",
        "body": (
            "CRM sync runs every 5 minutes for incremental updates. If specific tickets fail to sync, inspect Settings > "
            "Integrations > Sync Logs for field-validation errors such as missing required custom properties or "
            "exceeded CRM API quotas. Re-trigger a manual sync after fixing the field mapping."
        ),
    },
    {
        "filename": "kb_25_oauth2_token_401_errors.md",
        "title": "Fixing 401 Unauthorized and Expired OAuth2 Access Tokens",
        "category": "API & Integrations",
        "tags": "oauth2, 401 unauthorized, refresh token, scopes",
        "body": (
            "OAuth2 access tokens expire after 3600 seconds (1 hour). Use your long-lived refresh token against "
            "`/oauth/token` to obtain a fresh access token before expiry. If refresh fails with `invalid_grant`, the "
            "user revoked consent or the refresh token was already rotated; prompt the user to re-authenticate."
        ),
    },
    # --- Security & Privacy (5) ---
    {
        "filename": "kb_26_suspicious_login_incident.md",
        "title": "Responding to Suspicious Logins or Unauthorized Account Activity",
        "category": "Security & Privacy",
        "tags": "security breach, suspicious login, unauthorized, urgent",
        "body": (
            "If you notice unrecognized IP addresses or unexpected changes, immediately click 'Sign Out All Devices' "
            "in Profile > Security, reset your password, enable 2FA, and rotate all API keys. Forward the suspicious "
            "IP address and timestamp to Account Security so we can lock compromised tokens and review audit logs."
        ),
    },
    {
        "filename": "kb_27_gdpr_data_export_deletion.md",
        "title": "GDPR Data Subject Access Requests and Account Deletion",
        "category": "Security & Privacy",
        "tags": "gdpr, privacy, data deletion, dsar, compliance",
        "body": (
            "Workspace Owners can request a machine-readable GDPR JSON/CSV export or permanent personal-data erasure "
            "under Settings > Privacy > Compliance Requests. Automated verification completes within 24 hours, and "
            "erasure across primary databases and backups finishes within 30 days as required by GDPR Article 17."
        ),
    },
    {
        "filename": "kb_28_soc2_encryption_compliance.md",
        "title": "Requesting SOC 2 Type II Reports and Security Whitepapers",
        "category": "Security & Privacy",
        "tags": "soc2, iso27001, encryption, tls, aes256",
        "body": (
            "All customer data is encrypted in transit using TLS 1.3 and at rest using AES-256. Our latest SOC 2 Type II "
            "report, penetration test executive summary, and Data Processing Addendum (DPA) are available to active "
            "customers and evaluated prospects after signing a standard NDA through Security Support."
        ),
    },
    {
        "filename": "kb_29_ip_allowlist_configuration.md",
        "title": "Configuring Workspace IP Allowlists Safely",
        "category": "Security & Privacy",
        "tags": "ip allowlist, cidr, vpn, access control",
        "body": (
            "Admins on Pro and Enterprise plans can restrict dashboard and API logins to approved CIDR ranges under "
            "Settings > Security > Network Access. Always include your current VPN or office static IP before saving "
            "to avoid locking yourself out. Emergency IP bypass requires verification by two Workspace Owners."
        ),
    },
    {
        "filename": "kb_30_revoke_active_sessions.md",
        "title": "Revoking Active Browser Sessions and Mobile Tokens",
        "category": "Security & Privacy",
        "tags": "sessions, logout all, token revocation, lost laptop",
        "body": (
            "If a team member's laptop is lost or stolen, an Admin can open Settings > Team Members > [User] > Active "
            "Sessions and click 'Revoke All Sessions'. This invalidates browser cookies and mobile refresh tokens "
            "within 60 seconds without deleting the user's historical ticket notes."
        ),
    },
    # --- Feature Request & Product Usage (5) ---
    {
        "filename": "kb_31_auto_routing_workflow_rules.md",
        "title": "Setting Up Automated Ticket Routing and Tagging Rules",
        "category": "Feature Request",
        "tags": "automation, routing rules, triggers, tags, workflow",
        "body": (
            "Automated routing rules evaluate incoming tickets by category, priority, sentiment, and keywords to "
            "assign the right specialist queue. Rules run in top-to-bottom priority order under Settings > Automation. "
            "Test new rules in dry-run mode before enabling automatic team reassignments."
        ),
    },
    {
        "filename": "kb_32_custom_dashboard_saved_views.md",
        "title": "Creating Custom Queue Filters and Saved Ticket Views",
        "category": "Feature Request",
        "tags": "saved views, filters, queue, productivity",
        "body": (
            "Agents can filter the ticket queue by priority, sentiment, assigned team, and approval status, then click "
            "'Save View' to pin the filter to the sidebar. Team-wide shared views can be published by Admins so all "
            "agents work from standardized SLA queues."
        ),
    },
    {
        "filename": "kb_33_bulk_import_tickets_csv.md",
        "title": "Bulk Importing Historical Tickets from CSV",
        "category": "Feature Request",
        "tags": "bulk import, migration, csv, zendesk, freshdesk",
        "body": (
            "Migrating from another helpdesk is supported via Settings > Data > Import CSV. Required columns are "
            "`subject`, `description`, `customer_email`, and `created_at` (ISO-8601). Files up to 50,000 rows are "
            "processed asynchronously in the background and produce a row-level error log if any field is malformed."
        ),
    },
    {
        "filename": "kb_34_sla_business_hours_setup.md",
        "title": "Configuring SLA Targets and Regional Business Hours",
        "category": "Feature Request",
        "tags": "sla, business hours, response time, timezone",
        "body": (
            "Configure first-response and resolution SLA timers by priority level under Settings > SLA Policies. "
            "Attach custom regional business-hour calendars and public holidays so overnight or weekend hours pause "
            "the SLA clock accurately for non-urgent tickets."
        ),
    },
    {
        "filename": "kb_35_submit_feature_requests_roadmap.md",
        "title": "Submitting Feature Requests and Tracking the Public Roadmap",
        "category": "Feature Request",
        "tags": "feature request, roadmap, feedback, voting",
        "body": (
            "Customers can submit product ideas and upvote existing requests in the Feedback Portal. Requests with "
            "high customer demand are reviewed monthly by the Product Team. When a feature enters beta or ships, all "
            "subscribers who upvoted the item receive an automatic status update."
        ),
    },
]


SAMPLE_TICKETS: list[dict] = [
    {
        "ticket_code": "TKT-1001",
        "customer_name": "Aarav Mehta",
        "customer_email": "aarav.mehta@finpulse.io",
        "subject": "Charged twice for monthly Pro renewal",
        "description": "Hi team, I see two separate $49 charges on my Visa ending in 4412 from yesterday's renewal. Please check and refund the duplicate charge.",
        "status": "pending_review",
        "category": "Billing & Payments",
        "category_confidence": 0.96,
        "priority": "high",
        "priority_confidence": 0.91,
        "sentiment": "negative",
        "sentiment_score": 0.89,
        "assigned_team": "Billing Support",
        "is_duplicate": False,
        "draft_text": (
            "Hi Aarav,\n\nThank you for reaching out about the two $49 charges on your card ending in 4412. "
            "Sometimes a temporary authorization hold appears alongside a settled charge for 24-48 hours, "
            "but if two settled invoices were created we will refund the duplicate in full within 5-7 business days. "
            "Could you confirm whether you see two separate invoice numbers in Settings > Billing > Invoice History?\n\nBest regards,\nBilling Support"
        ),
        "retrieved_sources": ["kb_02_duplicate_charge_refund.md", "kb_03_download_invoices_receipts.md"],
        "approval_status": "pending",
    },
    {
        "ticket_code": "TKT-1002",
        "customer_name": "Sophia Chen",
        "customer_email": "sophia.chen@cloudcraft.dev",
        "subject": "Double billed on Visa 4412 yesterday",
        "description": "My credit card statement shows two $49 transactions for our Pro plan renewal yesterday. Can you reverse the extra charge?",
        "status": "pending_review",
        "category": "Billing & Payments",
        "category_confidence": 0.94,
        "priority": "high",
        "priority_confidence": 0.88,
        "sentiment": "negative",
        "sentiment_score": 0.84,
        "assigned_team": "Billing Support",
        "is_duplicate": True,
        "duplicate_of_code": "TKT-1001",
        "duplicate_similarity": 0.91,
        "draft_text": (
            "Hi Sophia,\n\nWe noticed this ticket closely matches an active duplicate-billing review. "
            "If two settled charges appear rather than a temporary 24-48 hour authorization hold, we will issue a "
            "full refund within 5-7 business days.\n\nBest regards,\nBilling Support"
        ),
        "retrieved_sources": ["kb_02_duplicate_charge_refund.md"],
        "approval_status": "pending",
    },
    {
        "ticket_code": "TKT-1003",
        "customer_name": "Liam O'Connor",
        "customer_email": "liam@northstarlogistics.com",
        "subject": "Locked out after losing 2FA phone",
        "description": "My phone was stolen over the weekend and I do not have my authenticator app or backup codes anymore. I need urgent help getting back into my admin account.",
        "status": "approved",
        "category": "Account & Login",
        "category_confidence": 0.97,
        "priority": "urgent",
        "priority_confidence": 0.93,
        "sentiment": "negative",
        "sentiment_score": 0.86,
        "assigned_team": "Account Security",
        "is_duplicate": False,
        "draft_text": (
            "Hi Liam,\n\nSorry to hear about your stolen phone. Another Organization Admin can reset your 2FA under "
            "Settings > Team Members. If you are the only Workspace Owner, please reply with your latest billing "
            "receipt ID so we can verify your identity and reset 2FA safely.\n\nBest regards,\nAccount Security"
        ),
        "retrieved_sources": ["kb_09_two_factor_auth_lockout.md", "kb_30_revoke_active_sessions.md"],
        "approval_status": "approved",
        "reviewed_by": "maya.patel@company.com",
    },
    {
        "ticket_code": "TKT-1004",
        "customer_name": "Elena Rostova",
        "customer_email": "elena@brightretail.co",
        "subject": "Getting 500 error on analytics dashboard",
        "description": "Every time I open the Analytics tab this morning I get a 500 Internal Server Error banner. Tried Chrome and Edge.",
        "status": "pending_review",
        "category": "Technical Bug",
        "category_confidence": 0.95,
        "priority": "high",
        "priority_confidence": 0.90,
        "sentiment": "negative",
        "sentiment_score": 0.92,
        "assigned_team": "Technical Engineering",
        "is_duplicate": False,
        "draft_text": (
            "Hi Elena,\n\nThanks for reporting the HTTP 500 error on the Analytics tab. Could you try a hard refresh "
            "(Ctrl+Shift+R) or incognito window and share the Request ID displayed on the error banner so our "
            "engineering team can inspect the trace immediately?\n\nBest regards,\nTechnical Engineering"
        ),
        "retrieved_sources": ["kb_14_dashboard_500_blank_screen.md", "kb_18_slow_analytics_loading.md"],
        "approval_status": "pending",
    },
    {
        "ticket_code": "TKT-1005",
        "customer_name": "Marcus Vance",
        "customer_email": "mvance@apexdata.ai",
        "subject": "API returning 429 rate limit errors during sync",
        "description": "Our nightly sync script started receiving HTTP 429 Too Many Requests responses around 02:00 UTC. What is our per-minute rate limit?",
        "status": "approved",
        "category": "API & Integrations",
        "category_confidence": 0.98,
        "priority": "medium",
        "priority_confidence": 0.87,
        "sentiment": "neutral",
        "sentiment_score": 0.72,
        "assigned_team": "Technical Engineering",
        "is_duplicate": False,
        "draft_text": (
            "Hi Marcus,\n\nStandard workspaces support 120 requests/minute per API key (600/minute on Enterprise). "
            "When HTTP 429 occurs, please honor the Retry-After header and add exponential backoff with jitter.\n\nBest regards,\nAPI Support"
        ),
        "retrieved_sources": ["kb_21_api_rate_limits_429.md"],
        "approval_status": "edited",
        "reviewed_by": "alex.kim@company.com",
    },
    {
        "ticket_code": "TKT-1006",
        "customer_name": "Priya Nair",
        "customer_email": "priya@verdehealth.org",
        "subject": "Suspicious login from unknown IP in Frankfurt",
        "description": "We received an alert about a login to our workspace from an unfamiliar IP in Frankfurt at 3 AM. Please help us lock down the account immediately!",
        "status": "pending_review",
        "category": "Security & Privacy",
        "category_confidence": 0.99,
        "priority": "urgent",
        "priority_confidence": 0.97,
        "sentiment": "negative",
        "sentiment_score": 0.95,
        "assigned_team": "Account Security",
        "is_duplicate": False,
        "draft_text": (
            "Hi Priya,\n\nPlease immediately click 'Sign Out All Devices' in Profile > Security, reset your password, "
            "verify 2FA is active, and rotate any API keys. Share the suspicious IP and timestamp with us so we can "
            "audit recent session tokens right away.\n\nBest regards,\nAccount Security"
        ),
        "retrieved_sources": ["kb_26_suspicious_login_incident.md", "kb_30_revoke_active_sessions.md"],
        "approval_status": "pending",
    },
    {
        "ticket_code": "TKT-1007",
        "customer_name": "Noah Williams",
        "customer_email": "noah@pixelstudio.design",
        "subject": "Love the new queue view — can we add custom SLA holidays?",
        "description": "Your new review queue interface is super clean! One request: we'd love to configure regional public holidays in our SLA business hours.",
        "status": "resolved",
        "category": "Feature Request",
        "category_confidence": 0.92,
        "priority": "low",
        "priority_confidence": 0.90,
        "sentiment": "positive",
        "sentiment_score": 0.96,
        "assigned_team": "Product Team",
        "is_duplicate": False,
        "draft_text": (
            "Hi Noah,\n\nThank you for the kind words! You can already attach regional business-hour calendars and "
            "public holidays under Settings > SLA Policies. Let us know if you need any extra customization!\n\nBest regards,\nProduct Support"
        ),
        "retrieved_sources": ["kb_34_sla_business_hours_setup.md", "kb_35_submit_feature_requests_roadmap.md"],
        "approval_status": "approved",
        "reviewed_by": "maya.patel@company.com",
    },
    {
        "ticket_code": "TKT-1008",
        "customer_name": "Hannah Kim",
        "customer_email": "hannah.kim@orbitpay.com",
        "subject": "Need SOC 2 Type II report for vendor review",
        "description": "Our compliance team is completing an annual vendor audit and needs your latest SOC 2 Type II report and DPA.",
        "status": "open",
        "category": "Security & Privacy",
        "category_confidence": 0.96,
        "priority": "medium",
        "priority_confidence": 0.85,
        "sentiment": "neutral",
        "sentiment_score": 0.78,
        "assigned_team": "Account Security",
        "is_duplicate": False,
    },
    {
        "ticket_code": "TKT-1009",
        "customer_name": "Carlos Rivera",
        "customer_email": "carlos@solarisenergy.mx",
        "subject": "CSV export shows broken Spanish accents in Excel",
        "description": "When I download our monthly ticket report CSV and open it in Excel, characters like ó and ñ turn into strange symbols.",
        "status": "pending_review",
        "category": "Technical Bug",
        "category_confidence": 0.91,
        "priority": "low",
        "priority_confidence": 0.84,
        "sentiment": "neutral",
        "sentiment_score": 0.68,
        "assigned_team": "Technical Engineering",
        "is_duplicate": False,
        "draft_text": (
            "Hi Carlos,\n\nOur CSV exports use UTF-8 encoding. In Excel, please open the file via Data > From Text/CSV "
            "and choose '65001: Unicode (UTF-8)' as the file origin, or export directly as XLSX.\n\nBest regards,\nTechnical Support"
        ),
        "retrieved_sources": ["kb_16_csv_export_encoding_issues.md"],
        "approval_status": "pending",
    },
    {
        "ticket_code": "TKT-1010",
        "customer_name": "Olivia Bennett",
        "customer_email": "olivia@harborops.co.uk",
        "subject": "How do I add our UK VAT number to invoices?",
        "description": "We need our VAT ID printed on all future monthly invoices for accounting. Where can I update this?",
        "status": "resolved",
        "category": "Billing & Payments",
        "category_confidence": 0.95,
        "priority": "low",
        "priority_confidence": 0.89,
        "sentiment": "neutral",
        "sentiment_score": 0.81,
        "assigned_team": "Billing Support",
        "is_duplicate": False,
        "draft_text": (
            "Hi Olivia,\n\nYou can add your company VAT ID under Settings > Billing > Billing Details so it appears on "
            "all upcoming invoices. You can also download past PDFs from Invoice History.\n\nBest regards,\nBilling Support"
        ),
        "retrieved_sources": ["kb_03_download_invoices_receipts.md"],
        "approval_status": "approved",
        "reviewed_by": "alex.kim@company.com",
    },
    {
        "ticket_code": "TKT-1011",
        "customer_name": "Daniel Park",
        "customer_email": "dpark@kinetixlabs.com",
        "subject": "SAML SSO failing with Invalid NameID error",
        "description": "After renewing our Okta certificate this morning, none of our 40 engineers can log in via SAML SSO. Getting Invalid NameID.",
        "status": "pending_review",
        "category": "Account & Login",
        "category_confidence": 0.94,
        "priority": "urgent",
        "priority_confidence": 0.96,
        "sentiment": "negative",
        "sentiment_score": 0.90,
        "assigned_team": "Account Security",
        "is_duplicate": False,
        "draft_text": (
            "Hi Daniel,\n\nPlease verify in Okta that the NameID format is set to EmailAddress and re-upload your "
            "new X.509 certificate under Settings > Security > Single Sign-On. Let us know if the error persists.\n\nBest regards,\nAccount Security"
        ),
        "retrieved_sources": ["kb_10_sso_saml_configuration.md"],
        "approval_status": "pending",
    },
    {
        "ticket_code": "TKT-1012",
        "customer_name": "Fatima Al-Zahra",
        "customer_email": "fatima@gulfcommerce.ae",
        "subject": "Slack alerts stopped posting to #support-triage",
        "description": "Since our former IT admin left the company last week, new ticket alerts stopped showing up in Slack.",
        "status": "pending_review",
        "category": "API & Integrations",
        "category_confidence": 0.93,
        "priority": "medium",
        "priority_confidence": 0.88,
        "sentiment": "neutral",
        "sentiment_score": 0.74,
        "assigned_team": "Technical Engineering",
        "is_duplicate": False,
        "draft_text": (
            "Hi Fatima,\n\nSlack tokens are tied to the authorizing user. A Slack Workspace Admin can reconnect the "
            "integration under Settings > Integrations > Slack and re-select #support-triage.\n\nBest regards,\nIntegrations Team"
        ),
        "retrieved_sources": ["kb_23_slack_integration_disconnected.md"],
        "approval_status": "rejected",
        "reviewed_by": "maya.patel@company.com",
    },
    {
        "ticket_code": "TKT-1013",
        "customer_name": "Ethan Brooks",
        "customer_email": "ethan@launchgrid.io",
        "subject": "Webhook HMAC signature mismatch in Node.js",
        "description": "Our webhook endpoint keeps rejecting payloads because our SHA256 signature verification fails after JSON.parse.",
        "status": "open",
        "category": "API & Integrations",
        "category_confidence": 0.97,
        "priority": "medium",
        "priority_confidence": 0.86,
        "sentiment": "neutral",
        "sentiment_score": 0.76,
        "assigned_team": "Technical Engineering",
        "is_duplicate": False,
    },
    {
        "ticket_code": "TKT-1014",
        "customer_name": "Chloe Dubois",
        "customer_email": "chloe@ateliermode.fr",
        "subject": "GDPR account deletion request for ex-customer",
        "description": "We need to complete a GDPR Article 17 erasure request for one of our European end users. Where do we submit this?",
        "status": "open",
        "category": "Security & Privacy",
        "category_confidence": 0.98,
        "priority": "high",
        "priority_confidence": 0.87,
        "sentiment": "neutral",
        "sentiment_score": 0.80,
        "assigned_team": "Account Security",
        "is_duplicate": False,
    },
    {
        "ticket_code": "TKT-1015",
        "customer_name": "Lucas Meyer",
        "customer_email": "lucas@alpinefreight.ch",
        "subject": "Can we import 12,000 old tickets from Zendesk?",
        "description": "We are switching to your platform next month and want to bring over 12,000 historical tickets via CSV.",
        "status": "resolved",
        "category": "Feature Request",
        "category_confidence": 0.86,
        "priority": "medium",
        "priority_confidence": 0.82,
        "sentiment": "positive",
        "sentiment_score": 0.88,
        "assigned_team": "Tier-1 Support",
        "is_duplicate": False,
        "draft_text": (
            "Hi Lucas,\n\nWelcome aboard! You can import up to 50,000 historical tickets per file via Settings > Data > "
            "Import CSV with columns subject, description, customer_email, and created_at.\n\nBest regards,\nOnboarding Support"
        ),
        "retrieved_sources": ["kb_33_bulk_import_tickets_csv.md"],
        "approval_status": "approved",
        "reviewed_by": "alex.kim@company.com",
    },
    {
        "ticket_code": "TKT-1016",
        "customer_name": "Mei Lin",
        "customer_email": "mei.lin@starlightedu.sg",
        "subject": "Attachment upload keeps timing out for 30MB log",
        "description": "I'm trying to attach a 30MB server log file to a bug ticket and the upload fails every time at 90%.",
        "status": "open",
        "category": "Technical Bug",
        "category_confidence": 0.93,
        "priority": "medium",
        "priority_confidence": 0.83,
        "sentiment": "negative",
        "sentiment_score": 0.77,
        "assigned_team": "Technical Engineering",
        "is_duplicate": False,
    },
    {
        "ticket_code": "TKT-1017",
        "customer_name": "David Miller",
        "customer_email": "dmiller@oakwoodhealth.org",
        "subject": "Card keeps failing with 3D Secure prompt",
        "description": "Trying to upgrade to Enterprise annual, but our corporate card fails at checkout even though funds are available.",
        "status": "open",
        "category": "Billing & Payments",
        "category_confidence": 0.95,
        "priority": "high",
        "priority_confidence": 0.88,
        "sentiment": "negative",
        "sentiment_score": 0.74,
        "assigned_team": "Billing Support",
        "is_duplicate": False,
    },
    {
        "ticket_code": "TKT-1018",
        "customer_name": "Isabella Rossi",
        "customer_email": "isabella@velocecommerce.it",
        "subject": "OAuth2 token expires after an hour with 401",
        "description": "Our integration stops syncing every 60 minutes with 401 Unauthorized. How are we supposed to keep it authenticated?",
        "status": "open",
        "category": "API & Integrations",
        "category_confidence": 0.96,
        "priority": "medium",
        "priority_confidence": 0.85,
        "sentiment": "neutral",
        "sentiment_score": 0.71,
        "assigned_team": "Technical Engineering",
        "is_duplicate": False,
    },
    {
        "ticket_code": "TKT-1019",
        "customer_name": "Ryan Cooper",
        "customer_email": "ryan@trailblazermedia.com",
        "subject": "Password reset link never arrives in inbox",
        "description": "I clicked Forgot Password three times over the last 30 minutes and nothing has shown up in Gmail or spam.",
        "status": "open",
        "category": "Account & Login",
        "category_confidence": 0.97,
        "priority": "high",
        "priority_confidence": 0.86,
        "sentiment": "negative",
        "sentiment_score": 0.82,
        "assigned_team": "Tier-1 Support",
        "is_duplicate": False,
    },
    {
        "ticket_code": "TKT-1020",
        "customer_name": "Ananya Sharma",
        "customer_email": "ananya@zenithcloud.in",
        "subject": "Great customer support experience this week!",
        "description": "Just wanted to thank your team for helping us migrate smoothly and configure our saved queue filters.",
        "status": "closed",
        "category": "Feature Request",
        "category_confidence": 0.78,
        "priority": "low",
        "priority_confidence": 0.95,
        "sentiment": "positive",
        "sentiment_score": 0.99,
        "assigned_team": "Tier-1 Support",
        "is_duplicate": False,
    },
]


def write_knowledge_base_articles(kb_dir: Path) -> int:
    """Write realistic Markdown knowledge base articles into data/knowledge_base/."""
    kb_dir.mkdir(parents=True, exist_ok=True)
    for article in KB_ARTICLES:
        file_path = kb_dir / article["filename"]
        content = (
            f"# {article['title']}\n\n"
            f"- **Category:** {article['category']}\n"
            f"- **Tags:** {article['tags']}\n\n"
            f"## Overview & Resolution\n\n"
            f"{article['body']}\n"
        )
        file_path.write_text(content, encoding="utf-8")
    return len(KB_ARTICLES)


def seed_database(reset: bool = False) -> dict[str, int]:
    """Populate SQLite with sample tickets, draft replies, and audit logs."""
    init_db()
    inserted = {"tickets": 0, "draft_replies": 0, "audit_logs": 0}
    now = datetime.now(timezone.utc)

    with SessionLocal() as db:
        if reset:
            db.query(AuditLog).delete()
            db.query(DraftReply).delete()
            db.query(Ticket).delete()
            db.commit()

        existing_codes = {
            code: tid
            for tid, code in db.execute(select(Ticket.id, Ticket.ticket_code)).all()
        }

        for idx, item in enumerate(SAMPLE_TICKETS):
            code = item["ticket_code"]
            if code in existing_codes:
                continue

            created_ts = now - timedelta(hours=(len(SAMPLE_TICKETS) - idx) * 3)
            duplicate_of_id = None
            if item.get("duplicate_of_code"):
                duplicate_of_id = existing_codes.get(item["duplicate_of_code"])

            ticket = Ticket(
                ticket_code=code,
                customer_name=item["customer_name"],
                customer_email=item["customer_email"],
                subject=item["subject"],
                description=item["description"],
                status=item["status"],
                category=item.get("category"),
                category_confidence=item.get("category_confidence"),
                priority=item.get("priority"),
                priority_confidence=item.get("priority_confidence"),
                sentiment=item.get("sentiment"),
                sentiment_score=item.get("sentiment_score"),
                assigned_team=item.get("assigned_team"),
                is_duplicate=item.get("is_duplicate", False),
                duplicate_of_id=duplicate_of_id,
                duplicate_similarity=item.get("duplicate_similarity"),
                created_at=created_ts,
                updated_at=created_ts,
            )
            db.add(ticket)
            db.flush()
            existing_codes[code] = ticket.id
            inserted["tickets"] += 1

            # Initial audit trail
            audit_entries = [
                AuditLog(
                    ticket_id=ticket.id,
                    action="ticket_created",
                    actor=item["customer_email"],
                    details=f"Ticket {code} submitted with subject '{item['subject']}'.",
                    created_at=created_ts,
                ),
                AuditLog(
                    ticket_id=ticket.id,
                    action="ticket_enriched",
                    actor="ai_pipeline",
                    details=(
                        f"Category={item.get('category')}, Priority={item.get('priority')}, "
                        f"Sentiment={item.get('sentiment')}, Team={item.get('assigned_team')}"
                    ),
                    created_at=created_ts + timedelta(seconds=5),
                ),
            ]

            if item.get("draft_text"):
                approval_status = item.get("approval_status", "pending")
                reviewed_by = item.get("reviewed_by")
                reviewed_at = (
                    created_ts + timedelta(minutes=12)
                    if approval_status in {"approved", "edited", "rejected"}
                    else None
                )
                draft = DraftReply(
                    ticket_id=ticket.id,
                    draft_text=item["draft_text"],
                    final_text=item["draft_text"] if approval_status in {"approved", "edited"} else None,
                    retrieved_sources=json.dumps(item.get("retrieved_sources", [])),
                    llm_provider=settings.llm_provider,
                    llm_model=settings.llm_model,
                    approval_status=approval_status,
                    reviewed_by=reviewed_by,
                    reviewed_at=reviewed_at,
                    created_at=created_ts + timedelta(seconds=8),
                    updated_at=reviewed_at or (created_ts + timedelta(seconds=8)),
                )
                db.add(draft)
                inserted["draft_replies"] += 1

                audit_entries.append(
                    AuditLog(
                        ticket_id=ticket.id,
                        action="draft_generated",
                        actor="ai_pipeline",
                        details=f"RAG draft generated using provider={settings.llm_provider}.",
                        created_at=created_ts + timedelta(seconds=8),
                    )
                )
                if reviewed_by:
                    audit_entries.append(
                        AuditLog(
                            ticket_id=ticket.id,
                            action=f"reply_{approval_status}",
                            actor=reviewed_by,
                            details=f"Human reviewer marked draft as {approval_status}.",
                            created_at=reviewed_at or created_ts + timedelta(minutes=12),
                        )
                    )

            db.add_all(audit_entries)
            inserted["audit_logs"] += len(audit_entries)

        db.commit()

        totals = {
            "tickets": db.scalar(select(func.count(Ticket.id))) or 0,
            "draft_replies": db.scalar(select(func.count(DraftReply.id))) or 0,
            "audit_logs": db.scalar(select(func.count(AuditLog.id))) or 0,
        }

    return {"inserted_tickets": inserted["tickets"], **totals}


def main() -> None:
    """CLI entrypoint for seeding KB articles and SQLite sample data."""
    parser = argparse.ArgumentParser(description="Seed KB articles and SQLite sample data.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Clear existing tickets, drafts, and audit logs before seeding.",
    )
    args = parser.parse_args()

    kb_count = write_knowledge_base_articles(settings.kb_dir)
    stats = seed_database(reset=args.reset)

    print(f"Knowledge base articles written: {kb_count} -> {settings.kb_dir}")
    print(f"Database URL: {settings.database_url}")
    print(
        "Database row counts -> "
        f"tickets: {stats['tickets']}, "
        f"draft_replies: {stats['draft_replies']}, "
        f"audit_logs: {stats['audit_logs']} "
        f"(newly inserted tickets: {stats['inserted_tickets']})"
    )


if __name__ == "__main__":
    main()
