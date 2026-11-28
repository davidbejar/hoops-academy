{{- /* The shared helpers and templates are in the library chart hoops-lib (ADR-0068). */ -}}

{{/* The container's secret environment (the YAML comment is part of the rendered Deployment). */}}
{{- define "finance-service.env" -}}
# Secrets created before the install (ADR-0012): the app role's and, with events, the broker user's. The schema owner's
# password reaches only the init container migrate (TM-01, ADR-0079).
env:
  - name: FINANCE_APP_PASSWORD
    valueFrom: {secretKeyRef: {name: {{ .Values.database.appSecret }}, key: password}}
  {{- if include "hoops-lib.eventsEnabled" . }}
  - name: KAFKA_SASL_PASSWORD
    valueFrom: {secretKeyRef: {name: {{ .Values.events.passwordSecret }}, key: password}}
  {{- end }}
{{- end -}}

{{/* The migration's environment (`finance-service migrate`: the database URL from the ConfigMap, the migrator's login). */}}
{{- define "finance-service.migrateEnv" -}}
env:
  - name: FINANCE_MIGRATOR_PASSWORD
    valueFrom: {secretKeyRef: {name: {{ .Values.database.migratorSecret }}, key: password}}
{{- end -}}

{{/* Ingress: only the Envoy proxies (Envoy Gateway's namespace). */}}
{{- define "finance-service.ingressFrom" -}}
- namespaceSelector:
    matchLabels:
      kubernetes.io/metadata.name: {{ .Values.networkPolicy.gatewayNamespace }}
{{- end -}}
