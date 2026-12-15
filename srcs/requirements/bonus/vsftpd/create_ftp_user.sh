#!/bin/sh

set -e

: "${FTP_USR:?FTP_USR is not set}"

FTP_PWD=$(cat /run/secrets/ftp_password)

: "${FTP_PWD:?FTP password is empty}"

if ! id "$FTP_USR" >/dev/null 2>&1; then
    adduser -h /var/www -s /bin/false -D "$FTP_USR"
    echo "${FTP_USR}:${FTP_PWD}" | chpasswd
fi

exec "$@"
