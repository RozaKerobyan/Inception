#!/bin/sh

set -e

DB_PASS=$(cat /run/secrets/db_password)
DB_ROOT=$(cat /run/secrets/db_root_password)

: "${DB_PASS:?DB password is empty}"
: "${DB_ROOT:?DB root password is empty}"

MYSQL_UID=$(id -u mysql)
MYSQL_GID=$(id -g mysql)

if find /var/lib/mysql ! -user "$MYSQL_UID" -o ! -group "$MYSQL_GID" | grep -q .; then
    echo "Fixing MariaDB data directory ownership..."
    chown -R mysql:mysql /var/lib/mysql
fi

if [ ! -d "/var/lib/mysql/mysql" ]; then

    mysql_install_db --user=mysql --datadir=/var/lib/mysql
    tfile=$(mktemp)

    cat << SQL > "$tfile"
USE mysql;
FLUSH PRIVILEGES;
DELETE FROM mysql.user WHERE User='';
DROP DATABASE IF EXISTS test;
DELETE FROM mysql.db WHERE Db='test';
DELETE FROM mysql.user
WHERE User='root'
AND Host NOT IN ('localhost', '127.0.0.1', '::1');

ALTER USER 'root'@'localhost' IDENTIFIED BY '${DB_ROOT}';

CREATE DATABASE ${DB_NAME} CHARACTER SET utf8 COLLATE utf8_general_ci;

CREATE USER '${DB_USER}'@'%' IDENTIFIED BY '${DB_PASS}';

GRANT ALL PRIVILEGES ON ${DB_NAME}.* TO '${DB_USER}'@'%';

FLUSH PRIVILEGES;
SQL

    /usr/bin/mysqld --user=mysql --bootstrap < "$tfile"

    rm -f "$tfile"
fi

exec /usr/bin/mysqld --user=mysql --skip-log-error
