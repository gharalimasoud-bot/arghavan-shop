# Recovery drill
Use an isolated PostgreSQL 16 instance and separate media directory, never the running shop database.
1. Verify backup archive readability using pg_restore --list and tar -tzf.
2. Restore with pg_restore --exit-on-error --no-owner into an empty isolated database.
3. Extract media into a separate directory; verify product image paths.
4. Configure a separate application instance with indexing disabled and no payment credentials.
5. Run manage.py check, compare order, product, variant and expense counts with backup-time records, and test login and checkout using fake data.
6. Record backup timestamp, restore duration, missing files and test results. Destroy the isolated instance after verification.
No production restore is authorized by this document. A successful drill is required before launch.
