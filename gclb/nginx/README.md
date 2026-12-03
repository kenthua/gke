### Generate ephemeral TLS certificates locally

```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/gcp-tls.key -out ssl/gcp-tls.crt -subj "/CN=example.com"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/nginx.key -out ssl/nginx.crt -subj "/CN=nginx"

kubectl create secret tls gcp-tls --cert=ssl/gcp-tls.crt --key=ssl/gcp-tls.key
kubectl create secret generic nginxsecret --from-file=ssl/nginx.crt --from-file=ssl/nginx.key
```

### GKE with HTTPS Ingress, secret managed certificate for L7 LB
The nginx app references the certificates from the secret

```
kubectl apply -f nginx-secure-app.yaml
kubectl apply -f nginx-service.yaml
kubectl apply -f nginx-ingress.yaml
```

### GKE with HTTPS Ingress via GCP managed certificate for L7 LB
The nginx app references the certificates from the secret

```
gcloud compute ssl-certificates create test-cert --certificate=ssl/gcp-tls.crt
--private-key=ssl/gcp-tls.key --project=$PROJECT_ID
kubectl apply -f nginx-secret-tls.yaml
kubectl apply -f nginx-secure-app.yaml
kubectl apply -f nginx-service.yaml
kubectl apply -f nginx-ingress-external-cert.yaml
```

### GKE with Internal TCP Load balancer L4 LB
The nginx app references the certificates from the secret

```
kubectl apply -f nginx-secret-tls.yaml
kubectl apply -f nginx-secure-app.yaml
kubectl apply -f nginx-service-internal.yaml
```