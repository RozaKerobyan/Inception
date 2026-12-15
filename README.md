*This project has been created as part of the 42 curriculum by rkerobya.*

# Inception

## Description

Inception is a system administration project from the 42 curriculum. Its goal is to build a small infrastructure using Docker and Docker Compose.

The project demonstrates how to create, configure, and manage multiple services running in separate containers. Each service is built from its own Dockerfile and communicates with other services through a dedicated Docker network.

The mandatory part consists of three services:

- **NGINX** — acts as the HTTPS entry point.
- **WordPress with PHP-FPM** — provides the website.
- **MariaDB** — stores WordPress data.

The project also includes bonus services:

- **Redis** — in-memory caching service.
- **vsftpd** — FTP server.
- **Adminer** — web-based database management tool.
- **CV Website** — a Flask-based personal website.
- **CV Admin** — an administration interface for the CV website.

### Project Structure

The project source files are organized as follows:

```text
INCEPTION/
├── Makefile
├── README.md
├── USER_DOC.md
├── DEV_DOC.md
└── srcs/
    ├── .env
    ├── docker-compose.yml
    └── requirements/
        ├── mariadb/
        │   ├── Dockerfile
        │   ├── conf/
        │   └── tools/
        ├── nginx/
        │   ├── Dockerfile
        │   ├── conf/
        │   └── tools/
        ├── wordpress/
        │   ├── Dockerfile
        │   ├── conf/
        │   └── tools/
        ├── bonus/
        │   ├── adminer/
        │   ├── redis/
        │   ├── vsftpd/
        │   └── website/
        └── tools/
```

Each service has its own configuration and Dockerfile where applicable.

### Main Design Choices

**Docker Compose**

Docker Compose is used to define and manage the entire infrastructure in one configuration file. It makes it possible to build, start, stop, and recreate all services together.

**Separate Containers**

Each service runs in its own container. This provides isolation, simplifies maintenance, and allows services to be managed independently.

**Custom Docker Images**

The project uses custom Dockerfiles to configure the services instead of relying on preconfigured application images for the main infrastructure.

**NGINX and HTTPS**

NGINX is the entry point for the WordPress website. It handles HTTPS connections using TLS 1.2 and TLS 1.3 and forwards PHP requests to PHP-FPM.

**Persistent Storage**

Named Docker volumes are used with host directories to preserve WordPress, MariaDB, and CV application data outside the containers.

**Custom Network**

A dedicated Docker bridge network allows containers to communicate using their service names.

### Technical Comparisons

#### Virtual Machines vs Docker

| Virtual Machines | Docker |
|---|---|
| Each VM runs a complete guest operating system. | Containers share the host OS kernel. |
| Requires more system resources. | Generally uses fewer resources. |
| Usually takes longer to start. | Containers start quickly. |
| Provides hardware-level virtualization. | Provides process and filesystem isolation. |

Docker was chosen because the project requires a lightweight, reproducible environment with multiple independent services.

#### Secrets vs Environment Variables

Secrets and environment variables are two different approaches to providing configuration and sensitive information to applications.

| Secrets | Environment Variables |
|---|---|
| Designed to store sensitive information, such as passwords, tokens, and private keys. | Used to pass configuration values to applications. |
| Usually provided through a dedicated secret-management mechanism. | Provided through the process environment. |
| Access can be restricted through permissions and secret-management policies. | May be exposed through process inspection, container inspection, or diagnostic output. |
| Often mounted as files or retrieved through a secret-management service. | Accessed directly by applications through environment variables. |
| Better suited for sensitive credentials. | Convenient for general application configuration. |

**Main differences:**

Secrets are intended to protect sensitive information throughout its storage and delivery to applications. They can provide controlled access, restricted permissions, and better separation from application configuration.

Environment variables are commonly used to configure applications, for example, by specifying database hosts, ports, usernames, and passwords. However, environment variables are not designed as a secure secret-storage mechanism. Their values may be accessible through process or container inspection.

**Project implementation:**

This project uses environment variables defined in the `.env` file for non-sensitive configuration values, such as the database name, database username, and FTP username.

Sensitive credentials are managed using Docker Compose secrets. The project requires six secret files stored in the `secrets/` directory at the project root, outside the `srcs/` directory.

The `.env` file and the `secrets/` directory are excluded from Git. Restrictive file permissions are used to protect these files.

#### Docker Network vs Host Network

| Docker Bridge Network | Host Network |
|---|---|
| Containers communicate through an isolated Docker network. | Containers share the host network namespace. |
| Services can use Docker DNS and service names. | Container networking is directly tied to the host. |
| Port publishing controls host access. | Port publishing is not used in the same way. |
| Provides better network isolation. | Provides less network isolation. |

This project uses a custom bridge network named `inception`. Host networking is not used.

#### Docker Volumes vs Bind Mounts

| Docker Volumes | Bind Mounts |
|---|---|
| Managed by Docker. | Use an explicit host filesystem path. |
| Stored in Docker-managed locations by default. | Stored at a path selected by the user. |
| Easier to manage independently of the host directory structure. | Convenient when direct access to host files is required. |
| Can be used for persistent container data. | Can also preserve data outside containers. |

This project uses Docker named volumes with bind-mount configuration. The data is stored in:

- `/home/$USER/data/wordpress`
- `/home/$USER/data/mariadb`
- `/home/$USER/data/cv`

## Instructions

### Prerequisites

- Linux virtual machine
- Docker Engine
- Docker Compose plugin
- GNU Make
- Git

### Installation

Clone the repository:

```bash
git clone <repository-url>
cd INCEPTION
```

Create and configure the environment file:

```bash
vim srcs/.env
chmod 600 srcs/.env
```

Set the required variables. See [DEV_DOC.md](DEV_DOC.md) for the configuration details.

Make sure the domain points to the virtual machine. For local access from the VM, add the following entry to `/etc/hosts`:

```text
127.0.0.1 rkerobya.42.fr
```

Build and start the infrastructure:

```bash
make build
```

Start the project without rebuilding:

```bash
make
```

Stop the project:

```bash
make down
```

For detailed usage instructions, see [USER_DOC.md](USER_DOC.md).

## Services and Access

| Service | Access |
|---|---|
| WordPress | `https://rkerobya.42.fr` |
| WordPress Administration | `https://rkerobya.42.fr/wp-admin` |
| Adminer | `http://localhost:8080` |
| CV Website | `http://localhost:8081` |
| CV Admin | `http://127.0.0.1:5001` |
| FTP | Port `21` |

NGINX listens on HTTPS port 443. The other services expose their configured ports as described above.

## Resources

The following resources were useful for understanding and implementing the project:

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Dockerfile Reference](https://docs.docker.com/reference/dockerfile/)
- [Docker Networking](https://docs.docker.com/engine/network/)
- [Docker Volumes](https://docs.docker.com/engine/storage/volumes/)
- [Docker Compose Secrets](https://docs.docker.com/compose/how-tos/use-secrets/)
- [NGINX Documentation](https://nginx.org/en/docs/)
- [WordPress Documentation](https://wordpress.org/documentation/)
- [PHP-FPM Documentation](https://www.php.net/manual/en/install.fpm.php)
- [MariaDB Documentation](https://mariadb.com/docs/)
- [Redis Documentation](https://redis.io/docs/)
- [vsftpd Documentation](https://security.appspot.com/vsftpd.html)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)

### AI Usage

AI tools were used as a learning and development assistant during the project.

They were used for:

- Understanding Docker, Docker Compose, networking, volumes, and container configuration.
- Explaining service interactions and troubleshooting configuration issues.
- Reviewing Dockerfiles, shell scripts, and Compose configuration.
- Helping investigate errors and interpret command output.
- Supporting the preparation and review of project documentation.

AI-generated suggestions were reviewed and tested before being applied. The project configuration, implementation decisions, and final validation were checked by the developer.

## Documentation

Additional project documentation:

- [USER_DOC.md](USER_DOC.md) — instructions for users and administrators.
- [DEV_DOC.md](DEV_DOC.md) — environment setup, development, and maintenance instructions.

