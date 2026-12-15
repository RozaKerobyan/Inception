FROM alpine:3.24.4

ARG PHP_VERSION=84
ARG WP_VERSION=7.1.4

RUN apk update && apk upgrade && apk add --no-cache \
    php${PHP_VERSION} \
    php${PHP_VERSION}-fpm \
    php${PHP_VERSION}-mysqli \
    php${PHP_VERSION}-curl \
    php${PHP_VERSION}-ctype \
    php${PHP_VERSION}-dom \
    php${PHP_VERSION}-exif \
    php${PHP_VERSION}-fileinfo \
    php${PHP_VERSION}-mbstring \
    php${PHP_VERSION}-openssl \
    php${PHP_VERSION}-xml \
    php${PHP_VERSION}-zip \
    php${PHP_VERSION}-pecl-redis \
    wget \
    unzip \
    php84-phar \
    curl && \
    sed -i "s|listen = 127.0.0.1:9000|listen = 9000|g" \
        /etc/php84/php-fpm.d/www.conf && \
    sed -i "s|;listen.owner = nobody|listen.owner = nobody|g" \
        /etc/php84/php-fpm.d/www.conf && \
    sed -i "s|;listen.group = nobody|listen.group = nobody|g" \
        /etc/php84/php-fpm.d/www.conf && \
    rm -f /var/cache/apk/*

WORKDIR /var/www

RUN wget https://wordpress.org/wordpress-${WP_VERSION}.zip && \
    unzip wordpress-${WP_VERSION}.zip && \
    cp -rf wordpress/* . && \
    rm -rf wordpress wordpress-${WP_VERSION}.zip

RUN ln -s /usr/bin/php84 /usr/bin/php && \
    wget -O /usr/local/bin/wp https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar && \
    chmod +x /usr/local/bin/wp && \
    mkdir -p /opt/plugins && \
    wget -O /opt/plugins/redis-cache.zip \
    https://downloads.wordpress.org/plugin/redis-cache.latest-stable.zip

COPY requirements/wordpress/conf/wp-config-create.sh \
    /usr/local/bin/wp-config-create.sh

RUN chmod +x /usr/local/bin/wp-config-create.sh && \
    chmod -R 0777 wp-content/

ENTRYPOINT ["/usr/local/bin/wp-config-create.sh"]

CMD ["/usr/sbin/php-fpm84", "-F"]
