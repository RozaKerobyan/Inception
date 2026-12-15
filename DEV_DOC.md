# Developer Documentation

This document describes how to configure, build, run, and maintain the Inception project.

## 1. Development Environment

### Prerequisites

Install the following tools in the Linux virtual machine:

- Docker Engine
- Docker Compose plugin
- GNU Make
- Git
- A Linux distribution supported by Docker

Verify the installations:

```bash
docker --version
docker compose version
make --version
git --version
```

## 2. Repository Structure

```text
INCEPTION/
├── DEV_DOC.md
├── .gitignore
├── Makefile
├── README.md
├── secrets
│   ├── cv_admin_password.txt
│   ├── cv_secret_key.txt
│   ├── db_password.txt
│   ├── db_root_password.txt
│   ├── ftp_password.txt
│   ├── redis_password.txt
│   └── wp_admin_password.txt
├── srcs
│   ├── docker-compose.yml
│   ├── .env
│   └── requirements
│       ├── bonus
│       │   ├── adminer
│       │   │   └── Dockerfile
│       │   ├── redis
│       │   │   └── Dockerfile
│       │   ├── vsftpd
│       │   │   ├── create_ftp_user.sh
│       │   │   └── Dockerfile
│       │   └── website
│       │       ├── admin_app.py
│       │       ├── app.py
│       │       ├── Dockerfile
│       │       ├── .dockerignore
│       │       ├── gunicorn_admin_config.py
│       │       ├── gunicorn_config.py
│       │       ├── nginx.conf
│       │       ├── requirements.txt
│       │       ├── static
│       │       │   ├── css
│       │       │   │   ├── admin.css
│       │       │   │   └── style.css
│       │       │   └── images
│       │       │       └── my.jpg
│       │       └── templates
│       │           ├── admin
│       │           │   ├── conversation.html
│       │           │   ├── dashboard.html
│       │           │   └── login.html
│       │           ├── chat.html
│       │           └── index.html
│       ├── mariadb
│       │   ├── conf
│       │   │   └── create_db.sh
│       │   ├── Dockerfile
│       │   ├── .dockerignore
│       │   └── tools
│       │       └── .gitkeep
│       ├── nginx
│       │   ├── conf
│       │   │   └── nginx.conf
│       │   ├── Dockerfile
│       │   ├── .dockerignore
│       │   └── tools
│       │       ├── rkerobya.42.fr.crt
│       │       └── rkerobya.42.fr.key
│       ├── tools
│       │   ├── rkerobya.42.fr.crt
│       │   └── rkerobya.42.fr.key
│       └── wordpress
│           ├── conf
│           │   └── wp-config-create.sh
│           ├── Dockerfile
│           ├── .dockerignore
│           └── tools
│               ├── .gitkeep
│               └── make_dir.sh
└── USER_DOC.md

```

Each service directory contains the files required to build and configure that service.

## 3. Environment Configuration

Docker Compose reads non-sensitive configuration values from `srcs/.env`.

### 3.1 Environment File

Create the environment file:

```bash
vim srcs/.env
```

Add the following variables:

```env
DB_NAME=wordpress
DB_USER=wpuser
FTP_USR=ftpuser
```

Use appropriate values for your environment.

Protect the file:

```bash
chmod 600 srcs/.env
```

The `.env` file must not be committed to Git.

### 3.2 Docker Secrets

Sensitive credentials are managed using Docker Compose secrets.

The project requires the following secret files:

| Secret file | Purpose |
|---|---|
| `db_password.txt` | MariaDB application user password |
| `db_root_password.txt` | MariaDB root password |
| `redis_password.txt` | Redis authentication password |
| `ftp_password.txt` | FTP user password |
| `cv_secret_key.txt` | Flask application secret key |
| `cv_admin_password.txt` | CV administrator password |
| `wp_admin_password.txt` | Wordpress admin password |

The `secrets/` directory is located in the project root, at the same level as `srcs/`. See the repository structure in Section 2.

Create the directory:

```bash
mkdir -p secrets
chmod 700 secrets
```

Create each secret file and enter its corresponding credential:

```bash
vim secrets/db_password.txt
vim secrets/db_root_password.txt
vim secrets/redis_password.txt
vim secrets/ftp_password.txt
vim secrets/cv_secret_key.txt
vim secrets/cv_admin_password.txt
vim secrets/wp_admin_password.txt
```

Restrict access to the secret files:

```bash
chmod 600 secrets/*.txt
```

Never commit the secrets directory or its contents to Git.

### 3.3 Configuration Requirements

Before starting the infrastructure, make sure that:

- `srcs/.env` exists and contains the required environment variables.
- All six Docker secret files exist in `secrets/`.
- The `.env` file and secret files have restrictive permissions.
- The credentials used by the services are consistent.

Docker Compose mounts the secret files into the corresponding containers under `/run/secrets/`.

The project also uses the host environment variable `USER` to
construct the persistent data paths. Make sure it is defined
in the environment when running Docker Compose.

### 3.4 Configuration Validation

Validate the Compose configuration:

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml config --quiet
```

If the command completes successfully, the Compose configuration is syntactically valid.

## 4. TLS Configuration

NGINX uses a certificate and private key mounted into the container.

The active certificate files are located in:

```text
srcs/requirements/nginx/tools/
```

The NGINX configuration references the certificate and private key inside the container.

Private keys must not be committed to the repository.

For local development, a locally generated certificate can be used. For a production environment, use a certificate issued by a trusted certificate authority.

## 5. Docker Compose

The main infrastructure is defined in:

```text
srcs/docker-compose.yml
```

The Compose file defines:

- Services and their build contexts.
- Custom Docker images.
- Container names.
- Environment variables.
- Published ports.
- Persistent volumes.
- Docker networks.
- Restart policies.

Validate the configuration without printing resolved environment values:

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml config --quiet
```

## 6. Building and Launching

The Makefile is located at the repository root.

Start the project:

```bash
make
```

Build images and start services:

```bash
make build
```

Stop the services:

```bash
make down
```

Rebuild and restart:

```bash
make re
```

Review the implementation of `clean` and `fclean` before running them. The current cleanup targets can remove persistent project data and Docker resources beyond the project.

## 7. Container Management

List running containers:

```bash
docker ps
```

List all containers:

```bash
docker ps -a
```

Inspect a container:

```bash
docker inspect nginx
```

Open a shell inside a container:

```bash
docker exec -it nginx sh
```

View logs:

```bash
docker logs nginx
```

Follow logs:

```bash
docker logs -f nginx
```

Restart a service:

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml restart nginx
```

## 8. Image Management

List images:

```bash
docker images
```

Build a specific service:

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml build nginx
```

Rebuild a service without using the build cache:

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml build --no-cache nginx
```

The project uses custom image names and version tags rather than the `latest` tag.

## 9. Networking

The services communicate through the custom Docker bridge network.

List networks:

```bash
docker network ls
```

Inspect the project network:

```bash
docker network inspect srcs_inception
```

Containers use service names for internal communication.

Examples:

- NGINX connects to WordPress through `wordpress:9000`.
- WordPress connects to MariaDB through `mariadb`.
- WordPress connects to Redis through `redis`.
- Adminer connects to MariaDB through `mariadb`.

The project does not use host networking.

## 10. Volumes and Data Persistence

The project uses three persistent Docker volumes configured with host bind paths.

| Volume | Host path | Data |
|---|---|---|
| `wp-volume` | `/home/$USER/data/wordpress` | WordPress files |
| `db-volume` | `/home/$USER/data/mariadb` | MariaDB database |
| `cv-volume` | `/home/$USER/data/cv` | CV SQLite database |

List volumes:

```bash
docker volume ls
```

Inspect a volume:

```bash
docker volume inspect srcs_wp-volume
```

The actual volume names may include the Compose project prefix.

Because the volumes use host directories, the data remains available when containers are recreated.

Avoid deleting the host data directories when rebuilding the project.

## 11. Debugging and Validation

### NGINX

```bash
docker exec nginx nginx -t
```

### MariaDB

```bash
docker logs mariadb
```

### WordPress PHP-FPM

```bash
docker logs wordpress
```

### Redis

```bash
docker exec redis redis-cli ping
```

### CV Application

```bash
docker logs cv-website
docker logs cv-admin
```

### Compose Status

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml ps
```

## 12. Environment Variables and Secrets

The project uses `srcs/.env` for non-sensitive configuration values, such as the database name, database username, and FTP username.

Sensitive credentials are managed using Docker Compose secrets stored in the project root `secrets/` directory, outside `srcs/`.

Docker Compose mounts the configured secret files into the corresponding containers under `/run/secrets/`. Application startup scripts explicitly read these files when credentials are required.

Keep the `.env` file and the `secrets/` directory outside version control. Use restrictive file permissions to protect sensitive information.

## 13. Git Practices

Before staging files, check the repository status:

```bash
git status --short
```

Check ignored files:

```bash
git check-ignore -v srcs/.env
```

The `.gitignore` file excludes:

- `srcs/.env`
- Private key files (`*.key`)

Never force-add environment files or private keys.

Before committing, inspect the staged changes:

```bash
git diff --cached --stat
git diff --cached --name-only
```

Make sure no credentials or private keys are included.

