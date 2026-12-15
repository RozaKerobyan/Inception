FROM alpine:3.24.4

RUN apk update && apk add --no-cache mariadb mariadb-client

RUN mkdir -p /var/run/mysqld && \
    chmod 777 /var/run/mysqld && \
    { echo '[mysqld]'; \
      echo 'skip-host-cache'; \
      echo 'skip-name-resolve'; \
      echo 'bind-address=0.0.0.0'; \
    } > /etc/my.cnf.d/docker.cnf && \
    sed -i "s|skip-networking|skip-networking=0|g" \
      /etc/my.cnf.d/mariadb-server.cnf

COPY requirements/mariadb/conf/create_db.sh /usr/local/bin/create_db.sh

RUN chmod +x /usr/local/bin/create_db.sh

EXPOSE 3306


CMD ["/usr/local/bin/create_db.sh"]
