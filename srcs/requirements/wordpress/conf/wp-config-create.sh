#!/bin/sh

set -e

: "${DB_NAME:?DB_NAME is not set}"
: "${DB_USER:?DB_USER is not set}"
: "${WP_TITLE:?WP_TITLE is not set}"
: "${WP_ADMIN_USER:?WP_ADMIN_USER is not set}"
: "${WP_ADMIN_EMAIL:?WP_ADMIN_EMAIL is not set}"
: "${DOMAIN_NAME:?DOMAIN_NAME is not set}"

mkdir -p /run/wordpress-secrets

cp /run/secrets/redis_password \
    /run/wordpress-secrets/redis_password

chown root:nobody /run/wordpress-secrets
chown root:nobody /run/wordpress-secrets/redis_password
chmod 750 /run/wordpress-secrets
chmod 440 /run/wordpress-secrets/redis_password

if [ ! -f /var/www/wp-config.php ]; then
    DB_PASS=$(cat /run/secrets/db_password)

    : "${DB_PASS:?DB password is empty}"

    cat << EOF_CONFIG > /var/www/wp-config.php
<?php
define( 'DB_NAME', '${DB_NAME}' );
define( 'DB_USER', '${DB_USER}' );
define( 'DB_PASSWORD', '${DB_PASS}' );
define( 'DB_HOST', 'mariadb' );
define( 'DB_CHARSET', 'utf8' );
define( 'DB_COLLATE', '' );
define( 'FS_METHOD', 'direct' );

\$table_prefix = 'wp_';

define( 'WP_DEBUG', false );

if ( ! defined( 'ABSPATH' ) ) {
    define( 'ABSPATH', __DIR__ . '/' );
}

define( 'WP_REDIS_HOST', 'redis' );
define( 'WP_REDIS_PORT', 6379 );
define( 'WP_REDIS_TIMEOUT', 1 );
define( 'WP_REDIS_READ_TIMEOUT', 1 );
define( 'WP_REDIS_DATABASE', 0 );
define( 'WP_REDIS_PASSWORD', trim( file_get_contents( '/run/wordpress-secrets/redis_password' ) ) );

require_once ABSPATH . 'wp-settings.php';
EOF_CONFIG
fi

echo "Waiting for MariaDB..."

DB_READY=0
ATTEMPTS=0

while [ "$ATTEMPTS" -lt 60 ]; do
    if php84 -r '
        $password = trim(file_get_contents("/run/secrets/db_password"));
        $db = new mysqli(
            "mariadb",
            getenv("DB_USER"),
            $password,
            getenv("DB_NAME")
        );
        exit($db->connect_errno ? 1 : 0);
    ' >/dev/null 2>&1; then
        DB_READY=1
        break
    fi

    ATTEMPTS=$((ATTEMPTS + 1))
    sleep 2
done

if [ "$DB_READY" -ne 1 ]; then
    echo "ERROR: MariaDB is not ready."
    exit 1
fi

echo "MariaDB is ready."

if ! wp core is-installed --allow-root; then
    echo "WordPress is not installed. Installing..."

    WP_ADMIN_PASSWORD=$(cat /run/secrets/wp_admin_password)

    : "${WP_ADMIN_PASSWORD:?WordPress admin password is empty}"

    wp core install \
        --url="https://${DOMAIN_NAME}" \
        --title="${WP_TITLE}" \
        --admin_user="${WP_ADMIN_USER}" \
        --admin_password="${WP_ADMIN_PASSWORD}" \
        --admin_email="${WP_ADMIN_EMAIL}" \
        --skip-email \
        --allow-root

    unset WP_ADMIN_PASSWORD

    echo "WordPress installation completed."
else
    echo "WordPress is already installed."
fi

echo "Waiting for Redis..."

REDIS_READY=0
ATTEMPTS=0

while [ "$ATTEMPTS" -lt 60 ]; do
    if php84 -r '
        $password = trim(file_get_contents(
            "/run/wordpress-secrets/redis_password"
        ));

        $redis = new Redis();

        if (!$redis->connect("redis", 6379, 1))
            exit(1);

        if (!$redis->auth($password))
            exit(1);

        exit(0);
    ' >/dev/null 2>&1; then
        REDIS_READY=1
        break
    fi

    ATTEMPTS=$((ATTEMPTS + 1))
    sleep 2
done

if [ "$REDIS_READY" -ne 1 ]; then
    echo "ERROR: Redis is not ready."
    exit 1
fi

echo "Redis is ready."

if ! wp plugin is-installed redis-cache --allow-root; then
    echo "Installing Redis Object Cache plugin..."

    wp plugin install /opt/plugins/redis-cache.zip \
        --activate \
        --allow-root
else
    echo "Redis Object Cache plugin is already installed."

    if ! wp plugin is-active redis-cache --allow-root; then
        echo "Activating Redis Object Cache plugin..."
        wp plugin activate redis-cache --allow-root
    fi
fi

if [ ! -f /var/www/wp-content/object-cache.php ]; then
    echo "Enabling Redis Object Cache..."

    wp redis enable --allow-root
else
    echo "Redis Object Cache drop-in already exists."
fi

echo "Checking Redis Object Cache status..."
wp redis status --allow-root

exec "$@"
