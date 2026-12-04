FROM alpine:3.24
RUN apk upgrade --no-cache && adduser -D appuser
COPY --from=hashicorp/vault:2.2 /bin/vault /vault
COPY init.sh /init.sh
USER appuser
CMD ["/init.sh"]
