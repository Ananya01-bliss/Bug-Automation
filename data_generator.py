import os
import random
import datetime
import pandas as pd
import numpy as np
from faker import Faker

# Seed configuration for reproducibility
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
fake = Faker()
Faker.seed(RANDOM_SEED)

# Fixed team members to simulate a real engineering/QA department
REPORTERS = [
    "Alice Vance", "Bob Smith", "Charlie Brown", "Diana Prince", 
    "Evan Wright", "Fiona Gallagher", "George Costanza"
]

ASSIGNEES = [
    "Grace Hopper", "Ken Thompson", "Linus Torvalds", "Ada Lovelace", 
    "Alan Turing", "Margaret Hamilton", "Guido van Rossum", "Dennis Ritchie"
]

MODULES = [
    "Authentication", "Payments", "UI/Frontend", "API", 
    "Database", "Reporting", "Notifications", "Search"
]

MODULE_PROBS = [0.15, 0.12, 0.20, 0.18, 0.10, 0.10, 0.08, 0.07]

BUG_TYPES = ["Functional", "UI", "Performance", "Security", "Crash", "Data"]
BUG_TYPE_PROBS = [0.35, 0.20, 0.15, 0.08, 0.12, 0.10]

SEVERITIES = ["Critical", "High", "Medium", "Low"]
SEVERITY_PROBS = [0.10, 0.25, 0.45, 0.20]

ENVIRONMENTS = ["Production", "Staging", "Development"]
ENV_PROBS = [0.30, 0.40, 0.30]

STATUSES = ["Open", "In Progress", "Resolved", "Closed", "Reopened"]
STATUS_PROBS = [0.10, 0.15, 0.20, 0.50, 0.05]

# Bug Title and Description templates for realistic generation
BUG_TEMPLATES = {
    "Authentication": {
        "Functional": [
            ("MFA prompt bypassed on session refresh", "Steps to reproduce:\n1. Log in with MFA enabled.\n2. Wait for session token to expire.\n3. Refresh page.\n\nExpected behavior: User is prompted for MFA again.\nActual behavior: Direct login success, MFA bypassed."),
            ("Password reset link expires in 2 minutes instead of 2 hours", "Steps to reproduce:\n1. Click 'Forgot Password'.\n2. Wait 2 minutes and click the link in email.\n\nExpected behavior: Link is valid for 2 hours.\nActual behavior: Link becomes invalid immediately."),
            ("SSO redirect loops indefinitely on custom domains", "SSO login loops between auth provider and callback URL. Logs show authentication state parameter mismatch.")
        ],
        "UI": [
            ("Sign-in button overlaps password visibility icon", "On viewports below 375px, the submit button overlaps the password eye-toggle icon."),
            ("Captcha image truncated in mobile browsers", "Captcha container doesn't scale properly on iOS Chrome and Safari, clipping the numbers.")
        ],
        "Performance": [
            ("LDAP sync locks main event loop on large batches", "LDAP user sync takes over 10 minutes, blocking normal login queries and causing timeouts."),
            ("Bcrypt password hashing latency spikes on high concurrent load", "Under load spikes (>100 req/s), Bcrypt queues build up, pushing login latency above 8 seconds.")
        ],
        "Security": [
            ("JWT token lacks signature validation on profile endpoint", "Sending a manipulated JWT signature is accepted by the server, allowing unauthorized user access."),
            ("Sensitive session cookies lack Secure/HttpOnly flags", "Session identifiers are exposed to javascript context and transmitted over raw HTTP.")
        ],
        "Crash": [
            ("OOM error in Auth service during high volume rate-limit triggers", "Memory leak in memory-store rate limiter when dealing with DDoS attacks."),
            ("NullPointerException when parsing OAuth profile payload without email", "Crashes backend with 500 error if external login provider returns empty email.")
        ],
        "Data": [
            ("Session token expiration timestamp stored in local time instead of UTC", "Causes immediate session logout for users in different time zones."),
            ("User permissions not updated in session cache after admin edit", "Cache doesn't invalidate after role modification, requiring manual logout to refresh.")
        ]
    },
    "Payments": {
        "Functional": [
            ("Subscription downgrade charges full price of new tier immediately", "Downgrading mid-month doesn't prorate, double-charging user for the remaining days."),
            ("Refund transactions fail silently when gateway responds with warning", "Refund shows as 'Successful' in portal but no call is captured in Stripe API logs.")
        ],
        "UI": [
            ("Credit card expiry input field rejects double digit months under 10", "Inputting '09' for September displays error 'Invalid month format'."),
            ("Payment success modal lacks checkmark SVG in dark mode", "Success icon is invisible against the dark background.")
        ],
        "Performance": [
            ("Stripe webhook processing delays exceed webhook timeout", "Processing webhook queues takes too long, causing Stripe to retry and duplicate events."),
            ("Database lockups during simultaneous subscription billing runs", "Billing cron job blocks user tables, freezing checkout flows for active users.")
        ],
        "Security": [
            ("Price parameter modification possible on checkout form submission", "Users can alter the product price in POST request body to check out at $0.01."),
            ("Stripe private key exposed in frontend bundle build", "Webpack bundle contains production secret key in plain text due to env mismatch.")
        ],
        "Crash": [
            ("DivisionByZero in invoice calculation for 100% coupon codes", "Applying 100% discount causes billing engine to divide by remaining price ($0), crashing process."),
            ("TypeError: Cannot read properties of undefined (reading 'payment_intent') on checkout page", "Occurs when payment intent creation fails due to network glitch.")
        ],
        "Data": [
            ("Invoice table currency column defaults to USD even when EUR charged", "Transaction records show correct amount but wrong currency symbol, skewing revenue reports."),
            ("Transaction status remains 'Pending' indefinitely if webhook fails", "No automatic retry mechanism for missed status-change notifications.")
        ]
    },
    "UI/Frontend": {
        "Functional": [
            ("Sidebar panel does not collapse on iPad screen sizes", "Clicking collapse trigger shifts layout but sidebar remains static."),
            ("Breadcrumb navigation displays wrong hierarchy on deep nested pages", "Shows 'Home > Settings > Profile' instead of 'Home > Settings > Account > Profile'.")
        ],
        "UI": [
            ("CSS flex alignment broken in customer dashboard cards", "Metric text overlaps with labels on 1080p resolution."),
            ("Font weight for headings is too light, causing low contrast on screens", "Contrast ratio is 2.5:1, failing WCAG compliance.")
        ],
        "Performance": [
            ("Excessive re-renders in bug list view on typing in filter input", "Lag of 200ms between keystrokes when list contains more than 100 items."),
            ("Lighthouse performance score drops to 45 due to unoptimized assets", "Large PNG icons blocking first contentful paint on initial page load.")
        ],
        "Security": [
            ("XSS vulnerability in user nickname display on dashboard header", "Entering '<script>alert()</script>' in name field executes code on page render."),
            ("HTML Injection in Markdown preview panel", "HTML elements are processed and executed instead of escaped.")
        ],
        "Crash": [
            ("React error boundary triggered when rendering empty charts", "No data state returns undefined inside drawing loop, crashing the entire dashboard."),
            ("Maximum call stack size exceeded on notification dropdown hover", "Recursive hover state trigger loops infinitely on specific screen heights.")
        ],
        "Data": [
            ("Localstorage state sync conflicts with API data updates", "Outdated filter preferences in local storage overwrite database defaults after reload."),
            ("Table sorting choices reset to default after page pagination", "Clicking page 2 resets sorted columns to 'date reported' ascending.")
        ]
    },
    "API": {
        "Functional": [
            ("POST /api/bugs returns 201 Created but database insert fails", "Response returns mock data while actual database transaction is rolled back."),
            ("PATCH endpoints ignore partial updates, overwriting entire objects", "Updating 'assignee' clears 'status' and 'priority' if they are missing from payload.")
        ],
        "UI": [
            ("Swagger UI documentation shows outdated API schema for users", "Request bodies shown in Swagger do not match current V2 endpoint requirements."),
            ("API sandbox console styling broken in developer docs", "Text inputs and JSON response blocks overflow container.")
        ],
        "Performance": [
            ("GET /api/bugs takes > 3s when filtering by module", "Database query missing index on 'module' column, forcing full table scan."),
            ("Rate limiting algorithm blocks legitimate requests under high load", "Token bucket size is too small, causing false positives for active sessions.")
        ],
        "Security": [
            ("IDOR in GET /api/bugs/{id} allows viewing unauthorized bugs", "Any authenticated user can read private bugs of other organizations by swapping ID."),
            ("Rate limit headers missing from public API endpoints", "Allows scraper bots to query public endpoints without restriction.")
        ],
        "Crash": [
            ("API crashes on multipart form upload with large file attachments", "Memory limit exceeded when processing files larger than 15MB without streaming."),
            ("Unhandled rejection when Redis cache is offline", "API crashes with ConnectionError instead of failing over to database directly.")
        ],
        "Data": [
            ("API returns duplicate records in paginated results", "Pagination order is unstable because sorted field has duplicate values without secondary key."),
            ("JSON response dates format inconsistent (some ISO-8601, some Epoch)", "Creates parsing errors in android and iOS client applications.")
        ]
    },
    "Database": {
        "Functional": [
            ("Foreign key constraint violation when deleting user profiles", "Deleting user fails because related bug history records are not deleted or set null."),
            ("Database migrations fail when upgrading database to schema v4.2", "Migration script tries to add NOT NULL column without default value on non-empty table.")
        ],
        "UI": [
            ("Database status page shows green even when database replication is delayed", "Replica is 4 hours behind but status indicator remains 'Healthy'."),
            ("Query analysis console text overlaps in administrative dashboard", "Long query strings break grid layout in admin UI.")
        ],
        "Performance": [
            ("Database connection pool exhausted during peak usage hours", "Pool size limited to 20, causing checkout and login request queue times to skyrocket."),
            ("Full table scan on search queries with wildcards", "Queries like '%title%' bypass BTREE index, causing disk reading bottlenecks.")
        ],
        "Security": [
            ("Database backups stored in public S3 bucket without encryption", "S3 bucket configuration permits public access to daily database dump files."),
            ("Database credentials stored in cleartext in docker-compose.yml", "Credentials committed to version control system in docker configuration.")
        ],
        "Crash": [
            ("PostgreSQL server crashes with fatal error out of shared memory", "Complex analytical queries with multiple joins run out of memory space."),
            ("Database connection lost error when query times out after 60s", "Long running report generation script times out, dropping client connections.")
        ],
        "Data": [
            ("Data corruption in historical metrics due to character encoding", "Special characters in bug descriptions stored as question marks due to LATIN1 database setting."),
            ("Duplicate bug IDs generated under high concurrent insertions", "Sequence generator lacks proper locks, causing unique constraint violations.")
        ]
    },
    "Reporting": {
        "Functional": [
            ("PDF export fails to generate for date ranges larger than 3 months", "Backend times out while trying to compile PDF containing large bug lists."),
            ("Report builder ignores timezone offset when aggregating monthly counts", "Bugs reported on 1st of month in UTC are grouped into previous month in localized reports.")
        ],
        "UI": [
            ("Chart labels overlap when more than 8 modules are displayed", "Labels in pie chart legends overflow box boundary."),
            ("Print stylesheet page break cut off halfway through metrics table", "Table rows are split in half across page boundaries during print.")
        ],
        "Performance": [
            ("Exporting 10k bugs to Excel freezes the browser tab", "Processing formatting and Excel structures in main browser thread blocks UI responses."),
            ("Dashboard charts take 6 seconds to render on initial loading", "App fetches raw records instead of pre-aggregated metrics from reporting service.")
        ],
        "Security": [
            ("Reports expose names of reporters in private security project", "PII data is visible to guest users who only have aggregated dashboard permissions."),
            ("Direct Object Reference in CSV download endpoint", "Users can access any report by guessing sequential integer IDs in download URL.")
        ],
        "Crash": [
            ("ZeroDivisionError in KPI computation when there are no closed bugs", "Average resolution time math crashes due to division by zero in count of closed bugs."),
            ("App crashes when exporting empty report payload to PDF", "PDF generator throws uncaught exception when input data array is empty.")
        ],
        "Data": [
            ("Completed report status shows 'Completed' but CSV is empty", "CSV generation fails mid-process, but status is updated to completed without validation."),
            ("Weekly digest report sent twice to team members", "Scheduler cron job fires twice due to overlapping timer trigger rules.")
        ]
    },
    "Notifications": {
        "Functional": [
            ("Slack notifications not triggered for Critical severity issues", "Webhook integration fails to map 'Critical' to the appropriate payload structure."),
            ("Email notifications blocked by spam filters due to missing SPF records", "Server domain lacks SPF and DKIM signatures, causing mail delivery failures.")
        ],
        "UI": [
            ("Desktop notification banner lacks close button on firefox", "Banner remains on screen until clicked or page refreshed."),
            ("Unread notification badge count is offset by 3px on mobile layouts", "Badge overlaps navigation icon.")
        ],
        "Performance": [
            ("Email sending task blocks API thread pool queue", "Sending emails synchronously halts processing of standard api endpoints during spikes."),
            ("Push notification dispatch latency exceeds 12 seconds", "APNS queue bottleneck slows delivery of real-time server status alerts.")
        ],
        "Security": [
            ("Verification code sent in SMS notification is visible in HTTP response logs", "SMS sending service response contains the token in body payloads."),
            ("Password reset notification contains unhashed activation keys in url parameters", "Exposed keys can be extracted from browser history and proxy server logs.")
        ],
        "Crash": [
            ("TypeError in mailer module when email template is missing variables", "Sending notification crashes process with undefined key template lookup error."),
            ("Notifications worker crashes due to uncaught connection timeout on Slack API", "Network hiccup crashes notification daemon, disabling alert system entirely.")
        ],
        "Data": [
            ("Notification preferences not respected for marketing alerts", "Users who opted out of notifications still receive automated update messages."),
            ("Notification delivery logs stored with wrong datetime offset", "Logs show sending occurred in future due to system clock desynchronization.")
        ]
    },
    "Search": {
        "Functional": [
            ("Global search fails to match exact bug IDs with dashes", "Searching for 'BUG-123' returns no results, while 'BUG 123' works."),
            ("Fuzzy search yields irrelevant matches for common terms like 'error'", "Search results page lists unrelated records, hiding the actual match on page 4.")
        ],
        "UI": [
            ("Search bar loses focus after entering each letter", "Component re-renders completely on state change, resetting cursor focus."),
            ("Autocomplete matches drop down behind navigation header bar", "Z-index of search suggestions container is lower than navbar z-index.")
        ],
        "Performance": [
            ("Autocomplete queries cause database CPU spikes under load", "Autocomplete sends API requests on every single keystroke instead of debouncing input."),
            ("Search indexing lag exceeds 3 hours for new bug submissions", "Updates are not searchable for hours after creation, slowing developer triage.")
        ],
        "Security": [
            ("Search result highlights contain raw HTML, bypassing sanitization", "Searching for specific characters allows injection of HTML inside snippet tag."),
            ("Search results include bug titles from projects user has no permission to view", "Index filter fails to restrict results by user's organization context.")
        ],
        "Crash": [
            ("Search engine crashes when query contains unescaped special characters", "Unescaped quotes or colons break Lucene syntax parser, throwing 500 error."),
            ("OutOfMemoryError on Elasticsearch nodes during full index rebuild", "Index settings configured with too small heap size for dataset volume.")
        ],
        "Data": [
            ("Search index is out of sync with database deleted records", "Deleted bugs still appear in search results, clicking them leads to 404 page."),
            ("Re-indexing script updates document status field with obsolete values", "Re-indexer reads from replica lag database, overwriting status updates in search indexes.")
        ]
    }
}

def get_resolution_offset_days(severity):
    """Vary resolution offset by severity:
       Critical: 1-5 days
       High: 3-10 days
       Medium: 5-20 days
       Low: 10-45 days
    """
    if severity == "Critical":
        return random.randint(1, 5)
    elif severity == "High":
        return random.randint(3, 10)
    elif severity == "Medium":
        return random.randint(5, 20)
    else: # Low
        return random.randint(10, 45)

def get_priority_for_severity(severity):
    """Align priority with severity with minor realistic variance."""
    rand = random.random()
    if severity == "Critical":
        return "P0" if rand < 0.85 else "P1"
    elif severity == "High":
        if rand < 0.15: return "P0"
        elif rand < 0.85: return "P1"
        else: return "P2"
    elif severity == "Medium":
        if rand < 0.15: return "P1"
        elif rand < 0.85: return "P2"
        else: return "P3"
    else: # Low
        return "P2" if rand < 0.15 else "P3"

def generate_bugs_dataset(output_path, num_records=850):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # We will simulate that "today" is 2026-06-27
    today = datetime.date(2026, 6, 27)
    start_date = today - datetime.timedelta(days=365)
    
    records = []
    
    for i in range(1, num_records + 1):
        bug_id = f"BUG-{i:04d}"
        
        # Select module and bug type based on skewed distributions
        module = np.random.choice(MODULES, p=MODULE_PROBS)
        bug_type = np.random.choice(BUG_TYPES, p=BUG_TYPE_PROBS)
        
        # Get title and description template, default if somehow missing
        templates = BUG_TEMPLATES.get(module, {}).get(bug_type, [])
        if templates:
            base_title, base_desc = random.choice(templates)
        else:
            base_title = f"{bug_type} issue detected in {module} module"
            base_desc = f"Steps to reproduce: Perform regular operations in the {module} view."
            
        # Add slight variation to title for uniqueness
        title = base_title
        if i % 3 == 0:
            title += f" [Trace ID: {random.randint(1000, 9999)}]"
            
        severity = np.random.choice(SEVERITIES, p=SEVERITY_PROBS)
        priority = get_priority_for_severity(severity)
        
        status = np.random.choice(STATUSES, p=STATUS_PROBS)
        environment = np.random.choice(ENVIRONMENTS, p=ENV_PROBS)
        
        # Uniformly generate reported date over the past year
        reported_days_ago = random.randint(2, 363)
        reported_date = start_date + datetime.timedelta(days=reported_days_ago)
        
        # Determine resolved date
        resolved_date = None
        if status in ["Resolved", "Closed"]:
            offset = get_resolution_offset_days(severity)
            potential_resolution = reported_date + datetime.timedelta(days=offset)
            
            # If the resolution date lies in the future, the bug can't be resolved yet.
            # Change status to Open/In Progress
            if potential_resolution >= today:
                status = random.choice(["Open", "In Progress"])
                resolved_date = None
            else:
                resolved_date = potential_resolution
                
        reporter = random.choice(REPORTERS)
        
        # If open, 20% chance of being unassigned. Otherwise select developer.
        if status == "Open" and random.random() < 0.20:
            assignee = "Unassigned"
        else:
            assignee = random.choice(ASSIGNEES)
            
        description = (
            f"{base_desc}\n\n"
            f"--- Additional Metadata ---\n"
            f"Browser: {fake.user_agent()}\n"
            f"Reported via automated system check: {str(random.choice([True, False]))}\n"
            f"Faker notes: {fake.sentence()}"
        )
        
        records.append({
            "bug_id": bug_id,
            "title": title,
            "description": description,
            "severity": severity,
            "priority": priority,
            "status": status,
            "module": module,
            "bug_type": bug_type,
            "environment": environment,
            "reported_date": reported_date.strftime("%Y-%m-%d"),
            "resolved_date": resolved_date.strftime("%Y-%m-%d") if resolved_date else None,
            "reporter": reporter,
            "assignee": assignee
        })
        
    df = pd.DataFrame(records)
    df.to_csv(output_path, index=False)
    print(f"Successfully generated {len(df)} records and saved to {output_path}")

if __name__ == "__main__":
    generate_bugs_dataset("data/bugs.csv")
