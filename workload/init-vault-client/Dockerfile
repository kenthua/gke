FROM alpine:3.21
RUN adduser -D appuser
COPY --from=hashicorp/vault:1.18 /bin/vault /vault
COPY init.sh /init.sh
USER appuser
CMD ["/init.sh"]
