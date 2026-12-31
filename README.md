# Trade Journal (Flask + MySQL)

Log trades, see P&L and win rate. Docker and CI/CD files are left for you to write.

## Config
- Port: 5000
- Health check: `/health`
- Env vars: `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DB` (defaults: localhost, journal, journal, journal)
- System packages to build `mysqlclient`: `gcc default-libmysqlclient-dev pkg-config`
- Tests: `pytest`
- The app creates the table itself.

## Your tasks
1. Write a `Dockerfile` and run the app + MySQL with `docker run`, using your own network and volume.
2. Remove both containers, recreate them, and check your trades are still there.
3. Convert it to a multi-stage build and compare image sizes.
4. Write `docker-compose.yml` with a MySQL healthcheck and `depends_on: condition: service_healthy`.
5. Keep passwords in `.env`, not in the compose file.
6. Deploy on EC2 (open ports 22 and 5000, port 8080 for Jenkins, restricted to your IP; do not expose 3306).
7. Jenkins pipeline: clone, build, run `pytest` inside the image, push to Docker Hub, deploy, curl `/health`.
8. Bonus: Kubernetes manifests (Deployment, Service, Secret, PVC).
