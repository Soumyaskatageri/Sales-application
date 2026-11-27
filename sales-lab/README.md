# Sales Lab (Flask + MySQL)
A beginner-friendly sales dashboard for learning app deployment, Docker, and database connectivity.


## Local run (Docker Desktop required)
1. Extract this folder.
2. Open a terminal in the folder.
3. Run `docker compose up --build`.
4. Open http://localhost:5000
5. Sign in: **admin / Admin123!**

A MySQL database is included as a second container. The app creates its tables and sample rows on first start.
- App: `sales-web` (port 5000)
- DB: `sales-db` (container port 3306; host port 3307)
- Health endpoint: http://localhost:5000/health

## Try it
- Login, see the seeded sales data, and add a sale.
- Delete a row to test a write operation.
- Refresh the page to confirm data persists in MySQL.
- Check `/health` to verify the app can query its database.

## Reset your local database (deletes all sales and account data)
`docker compose down -v` then `docker compose up --build`

## Architecture
Browser -> Flask web container -> MySQL container

For the AWS learning deployment, we'll replace the local MySQL container with Amazon RDS MySQL and deploy the Flask container on EC2, then later add ALB, Auto Scaling, S3/EFS, and multi-AZ RDS components.

> Demo credentials and secret values are for local learning only. Change credentials, secrets, and settings before any internet-facing deployment.
