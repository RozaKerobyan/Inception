# User Documentation

This document explains how to use and manage the Inception infrastructure.

## 1. Available Services

The project provides the following services:

| Service | Purpose |
|---|---|
| NGINX | Secure HTTPS access to the WordPress website. |
| WordPress | Website and content management system. |
| MariaDB | Database used by WordPress. |
| Redis | In-memory caching service. |
| vsftpd | FTP access to the WordPress files. |
| Adminer | Web interface for managing the database. |
| CV Website | Personal CV website. |
| CV Admin | Administration interface for CV messages. |

## 2. Starting the Project

Open a terminal in the project root directory:

```bash
cd INCEPTION
```

Start all services:

```bash
make
```

To rebuild the images and start the services:

```bash
make build
```

## 3. Stopping the Project

To stop the project containers:

```bash
make down
```

Stopping the containers does not normally remove the persistent data stored in the project volumes.

**Important:** Read the Makefile before using `make clean` or `make fclean`. These targets can delete persistent data.

## 4. Accessing the Services

Make sure the domain `rkerobya.42.fr` resolves to the virtual machine.

### WordPress

Website:

```text
https://rkerobya.42.fr
```

Administration panel:

```text
https://rkerobya.42.fr/wp-admin
```

Use the WordPress administrator account created during the initial WordPress setup.

### Adminer

Open:

```text
http://localhost:8080
```

Use the following connection details:

| Field | Value |
|---|---|
| System | MySQL |
| Server | mariadb |
| Username | Value of `DB_USER` |
| Password | `secrets/db_password.txt` |
| Database | Value of `DB_NAME` |

### CV Website

Open:

```text
http://localhost:8081
```

### CV Administration Panel

Open:

```text
http://127.0.0.1:5001
```

The administration interface requires the configured administrator password.

### FTP

The FTP service listens on port `21`.

Use the FTP username and password configured through `FTP_USR` and `secrets/ftp_password.txt`.

## 5. Managing Credentials

Non-sensitive configuration values are stored in:

```text
srcs/.env
```

Sensitive credentials are stored separately in the `secrets/` directory at the project root, outside the `srcs/` directory.

| Credential | File |
|---|---|
| WordPress database password | `secrets/db_password.txt` |
| MariaDB root password | `secrets/db_root_password.txt` |
| FTP password | `secrets/ftp_password.txt` |
| Redis password | `secrets/redis_password.txt` |
| CV application secret key | `secrets/cv_secret_key.txt` |
| CV administrator password | `secrets/cv_admin_password.txt` |

Keep the secrets directory private.

Check permissions:

```bash
stat -c '%a %n' secrets
stat -c '%a %n' secrets/*.txt
stat -c '%a %n' srcs/.env
```

The recommended permissions are `700` for the secrets directory and `600` for secret files and `.env`.

Never share credentials in screenshots, logs, or public repositories.

Both `srcs/.env` and `secrets/` are excluded from Git.

## 6. Checking Service Status

Check running containers:

```bash
docker ps
```

Check all containers, including stopped ones:

```bash
docker ps -a
```

Check service logs:

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml logs
```

Follow logs for a specific service:

```bash
docker compose --env-file srcs/.env \
  -f srcs/docker-compose.yml logs -f nginx
```

Replace `nginx` with another service name when needed.

Check the NGINX configuration:

```bash
docker exec nginx nginx -t
```

Check the Redis connection:

```bash
docker exec redis redis-cli ping
```

A successful Redis response is:

```text
PONG
```

Check the WordPress website response:

```bash
curl -kI https://rkerobya.42.fr
```

An HTTP response such as `200 OK` indicates that the website is responding.

## 7. Persistent Data

Project data is stored on the host machine:

| Data | Location |
|---|---|
| WordPress | `/home/$USER/data/wordpress` |
| MariaDB | `/home/$USER/data/mariadb` |
| CV application | `/home/$USER/data/cv` |

These directories preserve application data when containers are recreated.

Do not manually delete these directories unless you intend to remove the corresponding data.

## 8. Troubleshooting

### A service is not running

Check its status:

```bash
docker ps -a
```

Inspect its logs:

```bash
docker logs <container_name>
```

### WordPress cannot connect to the database

Check that MariaDB is running:

```bash
docker ps --filter name=mariadb
```

Inspect the MariaDB logs:

```bash
docker logs mariadb
```

Check that the database credentials in `srcs/.env` are correct.

### The website cannot be reached

Check:

- Whether NGINX is running.
- Whether port 443 is published.
- Whether the domain resolves to the correct VM address.
- Whether the NGINX configuration is valid.

### HTTPS certificate warning

A browser warning can appear when using a locally generated certificate that is not trusted by the client machine.

This does not necessarily mean that the HTTPS connection is not working.

