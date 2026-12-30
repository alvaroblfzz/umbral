# A small machine with FTP, SSH, web and SMB badly configured.
FROM ubuntu:24.04

RUN apt-get update \
 && apt-get install -y --no-install-recommends vsftpd openssh-server nginx samba \
 && rm -rf /var/lib/apt/lists/*

COPY vsftpd.conf /etc/vsftpd.conf
COPY nginx.conf /etc/nginx/sites-available/default
COPY smb.conf /etc/samba/smb.conf
COPY web/ /var/www/lab/
COPY start.sh /start.sh

# Made-up data, so that there is something to find.
# The .git folder is created here because git cannot store one inside a repository.
RUN mkdir -p /srv/ftp /srv/public /run/sshd /var/run/vsftpd/empty /var/www/lab/.git \
 && echo "Remember to delete the /backup folder of the website." > /srv/ftp/note.txt \
 && echo "Shopping list: bread and milk." > /srv/public/list.txt \
 && printf '[core]\n\trepositoryformatversion = 0\n\tbare = false\n' \
      > /var/www/lab/.git/config \
 && echo "ref: refs/heads/main" > /var/www/lab/.git/HEAD

CMD ["bash", "/start.sh"]
