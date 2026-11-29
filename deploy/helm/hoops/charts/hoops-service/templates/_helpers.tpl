{{- /* The shared helpers and templates are in the library chart hoops-lib (ADR-0068). */ -}}

{{/* The container's secret environment: secretEnv plus, with events on, the broker password of this service's SCRAM user
(WP71): Secret hoops-redpanda-<name>, created before the install. KAFKA_* stays the chart's while events are on. */}}
{{- define "hoops-service.env" -}}
{{- $fullname := include "hoops-lib.fullname" . }}
{{- $secretEnv := .Values.secretEnv }}
{{- if include "hoops-lib.eventsEnabled" . }}
{{- range $secretEnv }}
{{- if hasPrefix "KAFKA_" .name }}{{ fail (printf "%s: secretEnv %s is set by the chart while events are on (global.events.enabled)" $fullname .name) }}{{ end }}
{{- end }}
{{- $secretEnv = append $secretEnv (dict "name" "KAFKA_SASL_PASSWORD" "secretName" (printf "hoops-redpanda-%s" $fullname) "key" "password") }}
{{- end }}
{{- with $secretEnv }}
env:
  {{- include "hoops-service.secretEnvItems" . | trim | nindent 2 }}
{{- end }}
{{- end -}}

{{/* The migration's environment (TM-01, ADR-0079): Quarkus starts, runs Flyway as the migrator (migration.secretEnv) and
exits (QUARKUS_INIT_AND_EXIT) before the HTTP server, the broker client or a scheduler starts. On a fresh install the
database may not answer yet: Flyway retries (60 times, at most 10 s apart: about 10 minutes) instead of exiting into the
kubelet's back-off, so the service starts as soon as the schema is there. */}}
{{- define "hoops-service.migrateEnv" -}}
env:
  - name: QUARKUS_INIT_AND_EXIT
    value: "true"
  - name: QUARKUS_FLYWAY_MIGRATE_AT_START
    value: "true"
  - name: QUARKUS_FLYWAY_CONNECT_RETRIES
    value: "60"
  - name: QUARKUS_FLYWAY_CONNECT_RETRIES_INTERVAL
    value: "10S"
  {{- with .Values.migration.secretEnv }}
  {{- include "hoops-service.secretEnvItems" . | trim | nindent 2 }}
  {{- end }}
{{- end -}}

{{/* [{name, secretName, key, optional}] as env items. */}}
{{- define "hoops-service.secretEnvItems" -}}
{{- range . }}
- name: {{ .name }}
  valueFrom:
    secretKeyRef:
      name: {{ .secretName }}
      key: {{ .key }}
      {{- if .optional }}
      optional: true
      {{- end }}
{{- end }}
{{- end -}}


{{/* Ingress: the Envoy proxies (Envoy Gateway's namespace) and every pod of this namespace. */}}
{{- define "hoops-service.ingressFrom" -}}
- namespaceSelector:
    matchLabels:
      kubernetes.io/metadata.name: {{ .Values.networkPolicy.gatewayNamespace }}
- podSelector: {}
{{- end -}}
