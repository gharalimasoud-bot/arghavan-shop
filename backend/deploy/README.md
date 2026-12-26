# Deployment preparation (not production approved)
- Use a private server and a real domain. Generate independent random database and Django secrets outside Git. Set DJANGO_ALLOWED_HOSTS and PUBLIC_ORIGIN.
- Run docker compose config and docker compose up --build -d. Verify migrations, collectstatic, logs, and worker. Keep port 8000 bound to loopback.
- The Nginx example assumes host-visible static and media directories. Before deployment configure matching bind mounts in compose and grant the app user write access to media/static. Obtain certificates and validate nginx -t.
- Keep PUBLIC_INDEXING disabled and demo payments only until release approval.
- Run backup.sh with BACKUP_DIR outside the repository. Restrict access, encrypt backups, copy offsite, and test restore into a separate disposable database and media directory. Quiesce writes for a consistent database/media snapshot.
- Never restore over production without explicit approval. Schedule backups only after a successful restore drill.
- Remaining gates: checkout idempotency, stock reservation, authentication rate limits for all login paths, audit logging, real payment verification, dependency and browser tests.
