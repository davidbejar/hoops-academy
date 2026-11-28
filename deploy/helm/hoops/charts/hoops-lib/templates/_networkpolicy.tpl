{{- /*
NetworkPolicy of a workload that also limits its egress (core, game, athlete, pdf-service, finance-service, Keycloak;
TM-02, ADR-0079). Arguments (a dict):
  ctx      the calling chart's root context
  from     the peers of the first ingress rule, as the chart renders them (from "- " on, unindented)
  targets  egress targets {podLabels, port} of this namespace, in order (DNS comes first, the collector last)
  scrape   false: no ingress rule of its own for the collector (the first rule admits it already); default true
  labels   the object's labels as the chart renders them (default hoops-lib.labels)
Values read from the chart: networkPolicy.egress.{enabled, collector, extra}. With the umbrella's collector
(global.observability on, no otlpEndpoint) and an egress.collector, the collector may scrape the http port and receives
OTLP on its port; a workload without egress.collector (Keycloak) exports nothing and gets neither rule.
*/ -}}
{{- define "hoops-lib.networkPolicy" -}}
{{- $c := .ctx -}}
{{- $np := $c.Values.networkPolicy -}}
{{- $obs := dig "observability" dict ($c.Values.global | default dict) -}}
{{- $collector := and $obs.enabled (not $obs.otlpEndpoint) $np.egress.collector -}}
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: {{ include "hoops-lib.fullname" $c }}
  labels:
    {{- .labels | default (include "hoops-lib.labels" $c) | nindent 4 }}
spec:
  podSelector:
    matchLabels:
      {{- include "hoops-lib.selectorLabels" $c | nindent 6 }}
  policyTypes: [Ingress{{ if $np.egress.enabled }}, Egress{{ end }}]
  ingress:
    - from:
        {{- .from | trim | nindent 8 }}
      ports:
        - {port: http, protocol: TCP}
    {{- if and $collector (ne .scrape false) }}
    # the umbrella's collector scrapes /q/metrics (WP120); it holds no token, so the API stays closed to it
    - from:
        - podSelector:
            matchLabels:
              {{- toYaml $np.egress.collector.podLabels | nindent 14 }}
      ports:
        - {port: http, protocol: TCP}
    {{- end }}
  {{- if $np.egress.enabled }}
  egress:
    - to:
        - namespaceSelector:
            matchLabels: {kubernetes.io/metadata.name: kube-system}
          podSelector:
            matchLabels: {k8s-app: kube-dns}
      ports:
        - {port: 53, protocol: UDP}
        - {port: 53, protocol: TCP}
    {{- $targets := .targets }}
    {{- if $collector }}
    {{- $targets = append $targets $np.egress.collector }}
    {{- end }}
    {{- range $target := $targets }}
    - to:
        - podSelector:
            matchLabels:
              {{- toYaml $target.podLabels | nindent 14 }}
      ports:
        - {port: {{ $target.port }}, protocol: TCP}
    {{- end }}
    {{- with $np.egress.extra }}
    {{- toYaml . | nindent 4 }}
    {{- end }}
  {{- end }}
{{- end -}}
