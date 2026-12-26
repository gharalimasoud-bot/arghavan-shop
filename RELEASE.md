# Arghavan OS — V1.0 release candidate
## Demonstration
https://gharalimasoud-bot.github.io/arghavan-shop/presentation.html
The public demonstration is static and uses fictional data. It is not the Django application. Never enter real customer information.
## Backend handover
Django 5.2, PostgreSQL 16, Gunicorn, Docker Compose. See backend/deploy/README.md. Create secrets outside Git; configure HTTPS, persistent media and static paths. Create staff accounts privately and grant minimum permissions.
## Local isolated demonstration
Set DJANGO_DEBUG=1, DJANGO_SECRET_KEY to a locally generated secret, leave POSTGRES_HOST unset for SQLite, and keep PUBLIC_INDEXING disabled. Install backend/requirements.txt, then from backend run manage.py migrate, manage.py seed_demo, manage.py createsuperuser, and manage.py runserver. Use fictional data only.
## Release gates
- Backend regression and concurrency tests: previously passed; verify current commit.
- Release checks: browser smoke, dependency audit, isolated database restore; require green CI.
- Manual responsive visual review and complete staff/customer acceptance testing.
- Production backup/media recovery, TLS, monitoring and proxy validation.
- Real payment gateway verification, refunds, inventory reservation expiry, customer registration, shipping and legal/privacy policies.
- Actual catalog and approved images, SEO domain verification and explicit indexing approval.
No live payment or production launch is approved. No paid hosting or domain has been purchased.
