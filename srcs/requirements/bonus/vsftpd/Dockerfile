FROM alpine:3.24.4

RUN apk update && apk upgrade && \
    apk add --no-cache vsftpd

RUN sed -i "s|#chroot_local_user=YES|chroot_local_user=YES|g" /etc/vsftpd/vsftpd.conf && \
    sed -i "s|#local_enable=YES|local_enable=YES|g" /etc/vsftpd/vsftpd.conf && \
    sed -i "s|#write_enable=YES|write_enable=YES|g" /etc/vsftpd/vsftpd.conf && \
    sed -i "s|#local_umask=022|local_umask=007|g" /etc/vsftpd/vsftpd.conf

RUN echo "allow_writeable_chroot=YES" >> /etc/vsftpd/vsftpd.conf && \
    echo 'seccomp_sandbox=NO' >> /etc/vsftpd/vsftpd.conf && \
    echo 'pasv_enable=YES' >> /etc/vsftpd/vsftpd.conf

COPY requirements/bonus/vsftpd/create_ftp_user.sh /usr/local/bin/

RUN chmod +x /usr/local/bin/create_ftp_user.sh

WORKDIR /var/www

EXPOSE 21

ENTRYPOINT ["/usr/local/bin/create_ftp_user.sh"]

CMD ["/usr/sbin/vsftpd", "/etc/vsftpd/vsftpd.conf"]
