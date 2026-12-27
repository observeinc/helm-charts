# agent

![Version: 0.99.0](https://img.shields.io/badge/Version-0.99.0-informational?style=flat-square) ![Type: application](https://img.shields.io/badge/Type-application-informational?style=flat-square) ![AppVersion: 2.20.0](https://img.shields.io/badge/AppVersion-2.20.0-informational?style=flat-square)

Chart to install K8s collection stack based on Observe Agent

# Components

## node-logs-metrics

This service is a *daemonset* which means it runs on every node in the cluster. It is responsible for collecting logs from pods that are running on the node. In addition, it scrapes the API of the kubelet running on the node for metrics about the node and the pods running on the node.

## cluster-events

This service is a *single-instance deployment*. It's critical that this service is only a single instance since otherwise it would produce duplicate data. It is responsible for both scraping for Kubernetes events on startup as well as registering as a listener for any new Kubernetes events produced by the cluster. These events are then transformed and become the basis for the representation of all the resources in your Kubernetes cluster as well as any events that happen on those resources.

## cluster-metrics

This service is a *single-instance deployment*. It's critical that this service is only a single instance since otherwise it would produce duplicate data. It is responsible for pulling metrics from the Kubernetes API server and sending them to Observe.

## prometheus-scraper

This service is a *single-instance deployment*. It's critical that this service is only a single instance since otherwise it would produce duplicate data. It is responsible for scraping pods for Prometheus metrics is configured and runs.

## forwarder

This service is a *daemonset* which means it runs on every node in the cluster. It is responsible for receiving telemetry from the other services, specifically via an OTLP receiver and forwarding it to Observe. It can be used as the target for various instrumentation SDK's and clients as well. See [here](https://docs.observeinc.com/en/latest/content/observe-agent/ConfigureApplicationInstrumentation.html) for more details.

## monitor

This service is a *single-instance deployment*. It's critical that this service is only a single instance since otherwise it would produce duplicate data. It is responsible for monitoring the other containers of Observe Agent running by scraping the exposed Prometheus metrics of those agents. It's best practice to separate the monitoring of the agents from the agents themselves since if problems develop in those pipelines, we would need the agent telemetry to keep flowing in order to diagnose.

## fargate-collector

This service is an *OpenTelemetryCollector*, a custom resource that is managed by a OpenTelemetry Operator (must be installed separately) It is responsible for collecting logs and metrics from nodes when running on AWS Fargate. It injects a sidecar into every pod with the appropriate annotation, and scrapes the API of the kubelet of that node for metrics. Daemonsets are not allowed on fargate, so this service is intended as a replacement for the usual approach for node metric collection with the `node-logs-metrics` daemonset.

## Maintainers

| Name | Email | URL |
| ---- | ------ | --- |
| Observe | <support@observeinc.com> |  |

## Requirements

| Repository | Name | Version |
|------------|------|---------|
| https://open-telemetry.github.io/opentelemetry-helm-charts | cluster-events(opentelemetry-collector) | 0.159.0 |
| https://open-telemetry.github.io/opentelemetry-helm-charts | cluster-metrics(opentelemetry-collector) | 0.159.0 |
| https://open-telemetry.github.io/opentelemetry-helm-charts | prometheus-scraper(opentelemetry-collector) | 0.159.0 |
| https://open-telemetry.github.io/opentelemetry-helm-charts | node-logs-metrics(opentelemetry-collector) | 0.159.0 |
| https://open-telemetry.github.io/opentelemetry-helm-charts | monitor(opentelemetry-collector) | 0.159.0 |
| https://open-telemetry.github.io/opentelemetry-helm-charts | forwarder(opentelemetry-collector) | 0.159.0 |
| https://open-telemetry.github.io/opentelemetry-helm-charts | gateway(opentelemetry-collector) | 0.159.0 |
| https://open-telemetry.github.io/opentelemetry-helm-charts | prometheus-ta(opentelemetry-target-allocator) | 0.162.0 |

## Values

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| agent.config.clusterEvents | string | `nil` | Additional OTel collector config for cluster-events deployment |
| agent.config.clusterMetrics | string | `nil` | Additional OTel collector config for cluster-metrics deployment |
| agent.config.forwarder | string | `nil` | Additional OTel collector config for forwarder daemonset |
| agent.config.gateway | string | `nil` | Additional OTel collector config for gateway deployment |
| agent.config.global.debug.enabled | bool | `false` |  |
| agent.config.global.debug.verbosity | string | `"basic"` |  |
| agent.config.global.exporters.emitPrometheusTargetInfoMetrics | bool | `false` |  |
| agent.config.global.exporters.retryOnFailure.enabled | bool | `true` |  |
| agent.config.global.exporters.retryOnFailure.initialInterval | string | `"1s"` |  |
| agent.config.global.exporters.retryOnFailure.maxElapsedTime | string | `"5m"` |  |
| agent.config.global.exporters.retryOnFailure.maxInterval | string | `"30s"` |  |
| agent.config.global.exporters.sendingQueue.batch.enabled | bool | `false` |  |
| agent.config.global.exporters.sendingQueue.batch.flushTimeout | string | `"5s"` |  |
| agent.config.global.exporters.sendingQueue.batch.maxSize | int | `41943040` |  |
| agent.config.global.exporters.sendingQueue.batch.minSize | int | `0` |  |
| agent.config.global.exporters.sendingQueue.batch.sizer | string | `"bytes"` |  |
| agent.config.global.exporters.sendingQueue.enabled | bool | `true` |  |
| agent.config.global.exporters.timeout | string | `"10s"` |  |
| agent.config.global.externalWriteHashes | object | `{"enabled":false}` | Compute hash columns in the collector for external-write Iceberg source tables. When true, appends transform/identifiers_hash to the K8s objects pipeline and transform/metric_hashes to every pipeline that exports to prometheusremotewrite/observe. Only needed when a downstream writer appends to an Observe-schema Iceberg table directly (bypassing ingest). Leave false on the standard ingest path. |
| agent.config.global.fleet.configInterval | string | `"24h"` |  |
| agent.config.global.fleet.enabled | bool | `false` |  |
| agent.config.global.fleet.interval | string | `"10m"` |  |
| agent.config.global.overrides | string | `nil` | Additional OTel collector config for all agent deployments/daemonsets |
| agent.config.global.processors.batch.sendBatchMaxSize | int | `4096` |  |
| agent.config.global.processors.batch.sendBatchSize | int | `4096` |  |
| agent.config.global.processors.batch.timeout | string | `"5s"` |  |
| agent.config.global.processors.cloudResourceDetection.detectors | list | `["gcp","ecs","ec2","azure"]` | Detector lists for the cloud resourcedetection processor |
| agent.config.global.processors.k8sattributesNodeOnlyDaemonset | bool | `false` |  |
| agent.config.global.service.telemetry.loggingEncoding | string | `"console"` |  |
| agent.config.global.service.telemetry.loggingLevel | string | `"WARN"` |  |
| agent.config.global.service.telemetry.metricsLevel | string | `"normal"` |  |
| agent.config.monitor | string | `nil` | Additional OTel collector config for monitor deployment |
| agent.config.nodeLogsMetrics | string | `nil` | Additional OTel collector config for node-logs-metrics daemonset |
| agent.config.prometheusScraper | string | `nil` | Additional OTel collector config for prometheus-scraper deployment |
| agent.selfMonitor.enabled | bool | `true` |  |
| agent.selfMonitor.metrics.scrapeInterval | string | `"60s"` |  |
| application.GenAIMetrics.enabled | bool | `false` | Whether to build GenAI metrics from spans, following the OpenTelemetry GenAI semantic conventions. Spans longer than `node.forwarder.traces.maxSpanDuration` are not counted. Turn off the SDK's own GenAI metrics when enabling this, or the same calls are counted twice. |
| application.GenAIMetrics.include | list | `[]` | Builds metrics only from spans that match at least one entry. Each entry sets `serviceName`, `instrumentationScopeName`, or both, and a span matches when it has every field that is set. Empty means all GenAI spans. |
| application.GenAIMetrics.includeConversationId | bool | `false` | Adds `gen_ai.conversation.id` to the duration and token metrics. Each conversation becomes its own set of data points, so the number of series grows with the number of conversations. |
| application.GenAIMetrics.includeUserId | bool | `false` | Adds `user.id` to the duration metrics. The number of series grows with the number of users. |
| application.REDMetrics.enabled | bool | `false` | Whether to enable generating RED metrics from spans. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/connector/spanmetricsconnector#overview |
| application.REDMetrics.onlyGenerateForAPMSpans | bool | `true` | If enabled, this will skip generating RED metrics for spans that are not considered to be top level in APM (which are spans with kind Server, kind Consumer, or calls to DB or messaging system clients). If this is set to false, metrics generated for non APM spans will be suffixed with `.internal`. If this flag and trace sampling are both enabled, it will not be possible to deduce accurate RED metrics for non-APM spans. |
| application.REDMetrics.resourceDimensions | list | `["service.namespace","service.version","deployment.environment.name","k8s.pod.name","k8s.namespace.name","container.id","host.name"]` | List of resource attributes to include as dimensions for RED metrics. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/connector/spanmetricsconnector#overview |
| application.REDMetrics.spanDimensions | list | `["peer.db.name","peer.messaging.system","otel.status_description","observe.status_code"]` | List of span attributes to include as dimensions for RED metrics. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/connector/spanmetricsconnector#overview |
| application.REDMetrics.summaryMetrics.resourceDimensions | list | `["service.namespace","service.version","deployment.environment.name"]` | List of resource attributes to include as dimensions for summary RED metrics. Summary metrics have fewer dimensions than the full RED metrics and are named with a .summary suffix. Altering these dimensions will negatively impact query performence in APM. |
| application.REDMetrics.summaryMetrics.spanDimensions | list | `["peer.db.name","peer.messaging.system","observe.status_code"]` | List of span attributes to include as dimensions for summary RED metrics. Altering these dimensions will negatively impact query performence in APM. |
| application.prometheusScrape.enabled | bool | `false` |  |
| application.prometheusScrape.independentDeployment | bool | `false` |  |
| application.prometheusScrape.interval | string | `"60s"` |  |
| application.prometheusScrape.metricDropRegex | string | `""` |  |
| application.prometheusScrape.metricKeepRegex | string | `"(.*)"` |  |
| application.prometheusScrape.namespaceDropRegex | string | `"(.*istio.*|.*ingress.*|kube-system)"` |  |
| application.prometheusScrape.namespaceKeepRegex | string | `"(.*)"` |  |
| application.prometheusScrape.portKeepRegex | string | `".*metrics"` |  |
| application.prometheusScrape.targetAllocator.enabled | bool | `false` | Deploy the opentelemetry-target-allocator subchart so multiple scraper replicas can shard targets (consistent hashing). Required for replicaCount > 1; without it, every replica scrapes every target and produces duplicate samples. Requires independentDeployment=true and cadvisor.separate_pipeline=false. |
| application.prometheusScrape.targetAllocator.includeStaticScrapeConfigs | bool | `true` | Include the chart's static pod-metrics + cadvisor scrape jobs in the TA config alongside any CRD-discovered targets. Set false (with prometheusCR.enabled=true) for pure-CRD discovery. |
| application.prometheusScrape.targetAllocator.interval | string | `"30s"` | How often each scraper polls TA for assigned targets. Lower values catch short-lived targets (Kubernetes Jobs) sooner, at the cost of more requests. Use 1s if accurate capture of sub-minute Jobs matters. |
| application.prometheusScrape.targetAllocator.prometheusCR.enabled | bool | `false` | Discover scrape targets from Prometheus Operator ServiceMonitor / PodMonitor CRDs. Requires the operator CRDs in the cluster (the TA subchart's ClusterRole already grants the necessary reads). |
| application.prometheusScrape.targetAllocator.prometheusCR.podMonitorNamespaceSelector | object | `{}` | PodMonitor namespace selector. Empty (default) matches all namespaces. |
| application.prometheusScrape.targetAllocator.prometheusCR.podMonitorSelector | object | `{}` | PodMonitor label selector. Same shape and behavior as serviceMonitorSelector. |
| application.prometheusScrape.targetAllocator.prometheusCR.scrapeInterval | string | `""` | Default scrape interval for SMs/PMs that don't declare their own `interval`. Empty (default) leaves the field unrendered, so TA falls back to its built-in 30s default. |
| application.prometheusScrape.targetAllocator.prometheusCR.serviceMonitorNamespaceSelector | object | `{}` | ServiceMonitor namespace selector. Empty (default) matches all namespaces. |
| application.prometheusScrape.targetAllocator.prometheusCR.serviceMonitorSelector | object | `{}` | ServiceMonitor label selector. Empty (default) matches all SMs. Always rendered; TA treats omitted selectors as "match nothing". |
| application.prometheusScrape.timeout | string | `"10s"` | Per-target scrape timeout. Must be <= interval. Raise this for exporters that take longer than the default to render a response, such as jmx-exporter on a broker with many topics. |
| cluster-events.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key | string | `"observeinc.com/unschedulable"` |  |
| cluster-events.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator | string | `"DoesNotExist"` |  |
| cluster-events.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].key | string | `"kubernetes.io/os"` |  |
| cluster-events.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].operator | string | `"NotIn"` |  |
| cluster-events.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].values[0] | string | `"windows"` |  |
| cluster-events.clusterRole.create | bool | `false` |  |
| cluster-events.clusterRole.name | string | `"observe-agent-cluster-role"` |  |
| cluster-events.command.extraArgs[0] | string | `"start"` |  |
| cluster-events.command.extraArgs[1] | string | `"--observe-config=/observe-agent-conf/observe-agent.yaml"` |  |
| cluster-events.command.extraArgs[2] | string | `"--config=/conf/relay.yaml"` |  |
| cluster-events.command.name | string | `"observe-agent"` |  |
| cluster-events.configMap.create | bool | `false` |  |
| cluster-events.configMap.existingName | string | `"cluster-events"` |  |
| cluster-events.extraEnvsFrom | list | `[]` |  |
| cluster-events.extraEnvs[0].name | string | `"OTEL_K8S_POD_UID"` |  |
| cluster-events.extraEnvs[0].valueFrom.fieldRef.fieldPath | string | `"metadata.uid"` |  |
| cluster-events.extraEnvs[1].name | string | `"OBSERVE_CLUSTER_NAME"` |  |
| cluster-events.extraEnvs[1].valueFrom.configMapKeyRef.key | string | `"name"` |  |
| cluster-events.extraEnvs[1].valueFrom.configMapKeyRef.name | string | `"cluster-name"` |  |
| cluster-events.extraEnvs[2].name | string | `"OBSERVE_CLUSTER_UID"` |  |
| cluster-events.extraEnvs[2].valueFrom.configMapKeyRef.key | string | `"id"` |  |
| cluster-events.extraEnvs[2].valueFrom.configMapKeyRef.name | string | `"cluster-info"` |  |
| cluster-events.extraEnvs[3].name | string | `"TOKEN"` |  |
| cluster-events.extraEnvs[3].valueFrom.secretKeyRef.key | string | `"OBSERVE_TOKEN"` |  |
| cluster-events.extraEnvs[3].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| cluster-events.extraEnvs[3].valueFrom.secretKeyRef.optional | bool | `true` |  |
| cluster-events.extraVolumeMounts[0].mountPath | string | `"/observe-agent-conf"` |  |
| cluster-events.extraVolumeMounts[0].name | string | `"observe-agent-deployment-config"` |  |
| cluster-events.extraVolumes[0].configMap.defaultMode | int | `420` |  |
| cluster-events.extraVolumes[0].configMap.items[0].key | string | `"relay"` |  |
| cluster-events.extraVolumes[0].configMap.items[0].path | string | `"observe-agent.yaml"` |  |
| cluster-events.extraVolumes[0].configMap.name | string | `"observe-agent"` |  |
| cluster-events.extraVolumes[0].name | string | `"observe-agent-deployment-config"` |  |
| cluster-events.image | object | `{"pullPolicy":"IfNotPresent","repository":"observeinc/observe-agent","tag":"2.20.0"}` | --------------------------------------- # Same for each deployment/daemonset      # |
| cluster-events.initContainers[0].env[0].name | string | `"NAMESPACE"` |  |
| cluster-events.initContainers[0].env[0].valueFrom.fieldRef.fieldPath | string | `"metadata.namespace"` |  |
| cluster-events.initContainers[0].image | string | `"observeinc/kube-cluster-info:v0.11.14"` |  |
| cluster-events.initContainers[0].imagePullPolicy | string | `"Always"` |  |
| cluster-events.initContainers[0].name | string | `"kube-cluster-info"` |  |
| cluster-events.livenessProbe.httpGet.path | string | `"/status"` |  |
| cluster-events.livenessProbe.httpGet.port | int | `13133` |  |
| cluster-events.livenessProbe.initialDelaySeconds | int | `30` |  |
| cluster-events.livenessProbe.periodSeconds | int | `5` |  |
| cluster-events.mode | string | `"deployment"` |  |
| cluster-events.nameOverride | string | `"cluster-events"` | --------------------------------------- # Different for each deployment/daemonset # |
| cluster-events.namespaceOverride | string | `"observe"` |  |
| cluster-events.networkPolicy.egressRules[0] | object | `{}` |  |
| cluster-events.networkPolicy.enabled | bool | `true` |  |
| cluster-events.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| cluster-events.podAnnotations.observe_monitor_port | string | `"8888"` |  |
| cluster-events.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| cluster-events.podAnnotations.observe_monitor_scrape | string | `"true"` |  |
| cluster-events.podAnnotations.observeinc_com_scrape | string | `"false"` |  |
| cluster-events.ports.metrics.containerPort | int | `8888` |  |
| cluster-events.ports.metrics.enabled | bool | `true` |  |
| cluster-events.ports.metrics.protocol | string | `"TCP"` |  |
| cluster-events.ports.metrics.servicePort | int | `8888` |  |
| cluster-events.readinessProbe.httpGet.path | string | `"/status"` |  |
| cluster-events.readinessProbe.httpGet.port | int | `13133` |  |
| cluster-events.readinessProbe.initialDelaySeconds | int | `30` |  |
| cluster-events.readinessProbe.periodSeconds | int | `5` |  |
| cluster-events.resources.limits.memory | string | `"256Mi"` |  |
| cluster-events.resources.requests.cpu | string | `"150m"` |  |
| cluster-events.resources.requests.memory | string | `"256Mi"` |  |
| cluster-events.serviceAccount.create | bool | `false` |  |
| cluster-events.serviceAccount.name | string | `"observe-agent-service-account"` |  |
| cluster-events.tolerations | list | `[]` |  |
| cluster-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key | string | `"observeinc.com/unschedulable"` |  |
| cluster-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator | string | `"DoesNotExist"` |  |
| cluster-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].key | string | `"kubernetes.io/os"` |  |
| cluster-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].operator | string | `"NotIn"` |  |
| cluster-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].values[0] | string | `"windows"` |  |
| cluster-metrics.clusterRole.create | bool | `false` |  |
| cluster-metrics.clusterRole.name | string | `"observe-agent-cluster-role"` |  |
| cluster-metrics.command.extraArgs[0] | string | `"start"` |  |
| cluster-metrics.command.extraArgs[1] | string | `"--observe-config=/observe-agent-conf/observe-agent.yaml"` |  |
| cluster-metrics.command.extraArgs[2] | string | `"--config=/conf/relay.yaml"` |  |
| cluster-metrics.command.extraArgs[3] | string | `"--feature-gates=+exporter.prometheusremotewritexporter.EnableMultipleWorkers"` |  |
| cluster-metrics.command.name | string | `"observe-agent"` |  |
| cluster-metrics.configMap.create | bool | `false` |  |
| cluster-metrics.configMap.existingName | string | `"cluster-metrics"` |  |
| cluster-metrics.extraEnvsFrom | list | `[]` |  |
| cluster-metrics.extraEnvs[0].name | string | `"OTEL_K8S_POD_UID"` |  |
| cluster-metrics.extraEnvs[0].valueFrom.fieldRef.fieldPath | string | `"metadata.uid"` |  |
| cluster-metrics.extraEnvs[1].name | string | `"OBSERVE_CLUSTER_NAME"` |  |
| cluster-metrics.extraEnvs[1].valueFrom.configMapKeyRef.key | string | `"name"` |  |
| cluster-metrics.extraEnvs[1].valueFrom.configMapKeyRef.name | string | `"cluster-name"` |  |
| cluster-metrics.extraEnvs[2].name | string | `"OBSERVE_CLUSTER_UID"` |  |
| cluster-metrics.extraEnvs[2].valueFrom.configMapKeyRef.key | string | `"id"` |  |
| cluster-metrics.extraEnvs[2].valueFrom.configMapKeyRef.name | string | `"cluster-info"` |  |
| cluster-metrics.extraEnvs[3].name | string | `"TOKEN"` |  |
| cluster-metrics.extraEnvs[3].valueFrom.secretKeyRef.key | string | `"OBSERVE_TOKEN"` |  |
| cluster-metrics.extraEnvs[3].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| cluster-metrics.extraEnvs[3].valueFrom.secretKeyRef.optional | bool | `true` |  |
| cluster-metrics.extraVolumeMounts[0].mountPath | string | `"/observe-agent-conf"` |  |
| cluster-metrics.extraVolumeMounts[0].name | string | `"observe-agent-deployment-config"` |  |
| cluster-metrics.extraVolumes[0].configMap.defaultMode | int | `420` |  |
| cluster-metrics.extraVolumes[0].configMap.items[0].key | string | `"relay"` |  |
| cluster-metrics.extraVolumes[0].configMap.items[0].path | string | `"observe-agent.yaml"` |  |
| cluster-metrics.extraVolumes[0].configMap.name | string | `"observe-agent"` |  |
| cluster-metrics.extraVolumes[0].name | string | `"observe-agent-deployment-config"` |  |
| cluster-metrics.image | object | `{"pullPolicy":"IfNotPresent","repository":"observeinc/observe-agent","tag":"2.20.0"}` | --------------------------------------- # Same for each deployment/daemonset      # |
| cluster-metrics.initContainers[0].env[0].name | string | `"NAMESPACE"` |  |
| cluster-metrics.initContainers[0].env[0].valueFrom.fieldRef.fieldPath | string | `"metadata.namespace"` |  |
| cluster-metrics.initContainers[0].image | string | `"observeinc/kube-cluster-info:v0.11.14"` |  |
| cluster-metrics.initContainers[0].imagePullPolicy | string | `"Always"` |  |
| cluster-metrics.initContainers[0].name | string | `"kube-cluster-info"` |  |
| cluster-metrics.livenessProbe.httpGet.path | string | `"/status"` |  |
| cluster-metrics.livenessProbe.httpGet.port | int | `13133` |  |
| cluster-metrics.livenessProbe.initialDelaySeconds | int | `30` |  |
| cluster-metrics.livenessProbe.periodSeconds | int | `5` |  |
| cluster-metrics.mode | string | `"deployment"` |  |
| cluster-metrics.nameOverride | string | `"cluster-metrics"` | --------------------------------------- # Different for each deployment/daemonset # |
| cluster-metrics.namespaceOverride | string | `"observe"` |  |
| cluster-metrics.networkPolicy.egressRules[0] | object | `{}` |  |
| cluster-metrics.networkPolicy.enabled | bool | `true` |  |
| cluster-metrics.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| cluster-metrics.podAnnotations.observe_monitor_port | string | `"8888"` |  |
| cluster-metrics.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| cluster-metrics.podAnnotations.observe_monitor_scrape | string | `"true"` |  |
| cluster-metrics.podAnnotations.observeinc_com_scrape | string | `"false"` |  |
| cluster-metrics.ports.metrics.containerPort | int | `8888` |  |
| cluster-metrics.ports.metrics.enabled | bool | `true` |  |
| cluster-metrics.ports.metrics.protocol | string | `"TCP"` |  |
| cluster-metrics.ports.metrics.servicePort | int | `8888` |  |
| cluster-metrics.readinessProbe.httpGet.path | string | `"/status"` |  |
| cluster-metrics.readinessProbe.httpGet.port | int | `13133` |  |
| cluster-metrics.readinessProbe.initialDelaySeconds | int | `30` |  |
| cluster-metrics.readinessProbe.periodSeconds | int | `5` |  |
| cluster-metrics.resources.limits.memory | string | `"512Mi"` |  |
| cluster-metrics.resources.requests.cpu | string | `"250m"` |  |
| cluster-metrics.resources.requests.memory | string | `"512Mi"` |  |
| cluster-metrics.serviceAccount.create | bool | `false` |  |
| cluster-metrics.serviceAccount.name | string | `"observe-agent-service-account"` |  |
| cluster-metrics.tolerations | list | `[]` |  |
| cluster.deploymentEnvironment.name | string | `""` | deployment environment cluster runs in (e.g. testing, production, etc). populates to deployment.environment.name per https://opentelemetry.io/docs/specs/semconv/resource/deployment-environment/ |
| cluster.deploymentEnvironment.overrideApplication | bool | `true` | When true, `name` overrides any deployment environment set by applications. When false, `name` is only applied to telemetry that does not already set `deployment.environment.name` or `deployment.environment` (e.g. via `OTEL_RESOURCE_ATTRIBUTES` or the `resource.opentelemetry.io/deployment.environment.name` pod annotation). |
| cluster.events.customResources | list | `[]` | Custom resources to collect alongside the built-in objects. Each entry is a string or an object. A string is the CRD name, `<plural>.<group>` (for example `servicemonitors.monitoring.coreos.com`), or a bare `<plural>`, and is collected like the built-in objects: pulled every 15m and watched. Prefer the CRD name; a bare plural uses the first API group that serves it, which may be the wrong resource. An object is a single k8sobjects receiver entry, passed through as-is. List two per resource: one with `mode: watch`, and one with `mode: pull` and an `interval` such as `15m`. Without the pull, unchanged objects expire from Observe. See charts/agent/examples/custom-resources. |
| cluster.events.enabled | bool | `true` |  |
| cluster.events.pullInterval | string | `"20m"` | How often to pull namespaces to refresh the Cluster entity. The built-in objects and `customResources` strings are pulled every 15m regardless of this setting. |
| cluster.metadata.waitForInitialPoll | bool | `false` | whether to wait for the initial metadata poll to complete before processing telemetry |
| cluster.metadata.waitForInitialPollTimeout | string | `"10s"` | timeout for waiting for the initial metadata poll to complete |
| cluster.metrics.enabled | bool | `true` |  |
| cluster.metrics.interval | string | `"60s"` |  |
| cluster.name | string | `"observe-agent-monitored-cluster"` | name given to your cluster. popuplates to k8s.cluster.name per https://opentelemetry.io/docs/specs/semconv/resource/k8s/#cluster |
| cluster.namespaceOverride.value | string | `"observe"` |  |
| cluster.uidOverride.value | string | `""` |  |
| forwarder.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key | string | `"observeinc.com/unschedulable"` |  |
| forwarder.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator | string | `"DoesNotExist"` |  |
| forwarder.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].key | string | `"kubernetes.io/os"` |  |
| forwarder.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].operator | string | `"NotIn"` |  |
| forwarder.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].values[0] | string | `"windows"` |  |
| forwarder.clusterRole.create | bool | `false` |  |
| forwarder.clusterRole.name | string | `"observe-agent-cluster-role"` |  |
| forwarder.command.extraArgs[0] | string | `"start"` |  |
| forwarder.command.extraArgs[1] | string | `"--observe-config=/observe-agent-conf/observe-agent.yaml"` |  |
| forwarder.command.extraArgs[2] | string | `"--config=/conf/relay.yaml"` |  |
| forwarder.command.extraArgs[3] | string | `"--feature-gates=+connector.spanmetrics.includeCollectorInstanceID"` |  |
| forwarder.command.name | string | `"observe-agent"` |  |
| forwarder.configMap.create | bool | `false` |  |
| forwarder.configMap.existingName | string | `"forwarder"` |  |
| forwarder.extraEnvsFrom | list | `[]` |  |
| forwarder.extraEnvs[0].name | string | `"OTEL_K8S_POD_UID"` |  |
| forwarder.extraEnvs[0].valueFrom.fieldRef.fieldPath | string | `"metadata.uid"` |  |
| forwarder.extraEnvs[1].name | string | `"OBSERVE_CLUSTER_NAME"` |  |
| forwarder.extraEnvs[1].valueFrom.configMapKeyRef.key | string | `"name"` |  |
| forwarder.extraEnvs[1].valueFrom.configMapKeyRef.name | string | `"cluster-name"` |  |
| forwarder.extraEnvs[2].name | string | `"OBSERVE_CLUSTER_UID"` |  |
| forwarder.extraEnvs[2].valueFrom.configMapKeyRef.key | string | `"id"` |  |
| forwarder.extraEnvs[2].valueFrom.configMapKeyRef.name | string | `"cluster-info"` |  |
| forwarder.extraEnvs[3].name | string | `"K8S_NODE_NAME"` |  |
| forwarder.extraEnvs[3].valueFrom.fieldRef.fieldPath | string | `"spec.nodeName"` |  |
| forwarder.extraEnvs[4].name | string | `"TOKEN"` |  |
| forwarder.extraEnvs[4].valueFrom.secretKeyRef.key | string | `"OBSERVE_TOKEN"` |  |
| forwarder.extraEnvs[4].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| forwarder.extraEnvs[4].valueFrom.secretKeyRef.optional | bool | `true` |  |
| forwarder.extraEnvs[5].name | string | `"TRACE_TOKEN"` |  |
| forwarder.extraEnvs[5].valueFrom.secretKeyRef.key | string | `"TRACE_TOKEN"` |  |
| forwarder.extraEnvs[5].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| forwarder.extraEnvs[5].valueFrom.secretKeyRef.optional | bool | `true` |  |
| forwarder.extraVolumeMounts[0].mountPath | string | `"/observe-agent-conf"` |  |
| forwarder.extraVolumeMounts[0].name | string | `"observe-agent-deployment-config"` |  |
| forwarder.extraVolumes[0].configMap.defaultMode | int | `420` |  |
| forwarder.extraVolumes[0].configMap.items[0].key | string | `"relay"` |  |
| forwarder.extraVolumes[0].configMap.items[0].path | string | `"observe-agent.yaml"` |  |
| forwarder.extraVolumes[0].configMap.name | string | `"observe-agent"` |  |
| forwarder.extraVolumes[0].name | string | `"observe-agent-deployment-config"` |  |
| forwarder.image | object | `{"pullPolicy":"IfNotPresent","repository":"observeinc/observe-agent","tag":"2.20.0"}` | --------------------------------------- # Same for each deployment/daemonset      # |
| forwarder.initContainers[0].env[0].name | string | `"NAMESPACE"` |  |
| forwarder.initContainers[0].env[0].valueFrom.fieldRef.fieldPath | string | `"metadata.namespace"` |  |
| forwarder.initContainers[0].image | string | `"observeinc/kube-cluster-info:v0.11.14"` |  |
| forwarder.initContainers[0].imagePullPolicy | string | `"Always"` |  |
| forwarder.initContainers[0].name | string | `"kube-cluster-info"` |  |
| forwarder.livenessProbe.httpGet.path | string | `"/status"` |  |
| forwarder.livenessProbe.httpGet.port | int | `13133` |  |
| forwarder.livenessProbe.initialDelaySeconds | int | `30` |  |
| forwarder.livenessProbe.periodSeconds | int | `5` |  |
| forwarder.mode | string | `"daemonset"` | The forwarder is run as a daemonset by default, but can be run as a deployment by setting mode to "deployment". Deployment mode must be used when running in a serverless environment (ex: EKS Fargate) where daemonsets are not supported. |
| forwarder.nameOverride | string | `"forwarder"` | --------------------------------------- # Different for each deployment/daemonset # |
| forwarder.namespaceOverride | string | `"observe"` |  |
| forwarder.networkPolicy.egressRules[0] | object | `{}` |  |
| forwarder.networkPolicy.enabled | bool | `true` |  |
| forwarder.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| forwarder.podAnnotations.observe_monitor_port | string | `"8888"` |  |
| forwarder.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| forwarder.podAnnotations.observe_monitor_scrape | string | `"true"` |  |
| forwarder.podAnnotations.observeinc_com_scrape | string | `"false"` |  |
| forwarder.ports.metrics.containerPort | int | `8888` |  |
| forwarder.ports.metrics.enabled | bool | `true` |  |
| forwarder.ports.metrics.protocol | string | `"TCP"` |  |
| forwarder.ports.metrics.servicePort | int | `8888` |  |
| forwarder.readinessProbe.httpGet.path | string | `"/status"` |  |
| forwarder.readinessProbe.httpGet.port | int | `13133` |  |
| forwarder.readinessProbe.initialDelaySeconds | int | `30` |  |
| forwarder.readinessProbe.periodSeconds | int | `5` |  |
| forwarder.replicaCount | int | `1` | The `replicaCount` is only used when `mode` is set to "deployment". It is ignored when `mode` is set to "daemonset". In deployment mode, this sets the number of replicas (ie the number of forwarder pods to run). |
| forwarder.resources.limits.memory | string | `"512Mi"` |  |
| forwarder.resources.requests.cpu | string | `"300m"` |  |
| forwarder.resources.requests.memory | string | `"512Mi"` |  |
| forwarder.service.enabled | bool | `true` |  |
| forwarder.service.type | string | `"ClusterIP"` |  |
| forwarder.serviceAccount.create | bool | `false` |  |
| forwarder.serviceAccount.name | string | `"observe-agent-service-account"` |  |
| forwarder.tolerations | list | `[]` |  |
| gateway.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key | string | `"observeinc.com/unschedulable"` |  |
| gateway.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator | string | `"DoesNotExist"` |  |
| gateway.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].key | string | `"kubernetes.io/os"` |  |
| gateway.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].operator | string | `"NotIn"` |  |
| gateway.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].values[0] | string | `"windows"` |  |
| gateway.clusterRole.create | bool | `false` |  |
| gateway.clusterRole.name | string | `"observe-agent-cluster-role"` |  |
| gateway.command.extraArgs[0] | string | `"start"` |  |
| gateway.command.extraArgs[1] | string | `"--observe-config=/observe-agent-conf/observe-agent.yaml"` |  |
| gateway.command.extraArgs[2] | string | `"--config=/conf/relay.yaml"` |  |
| gateway.command.extraArgs[3] | string | `"--feature-gates=+connector.spanmetrics.includeCollectorInstanceID"` |  |
| gateway.command.name | string | `"observe-agent"` |  |
| gateway.configMap.create | bool | `false` |  |
| gateway.configMap.existingName | string | `"gateway"` |  |
| gateway.extraEnvsFrom | list | `[]` |  |
| gateway.extraEnvs[0].name | string | `"OTEL_K8S_POD_UID"` |  |
| gateway.extraEnvs[0].valueFrom.fieldRef.fieldPath | string | `"metadata.uid"` |  |
| gateway.extraEnvs[1].name | string | `"OBSERVE_CLUSTER_NAME"` |  |
| gateway.extraEnvs[1].valueFrom.configMapKeyRef.key | string | `"name"` |  |
| gateway.extraEnvs[1].valueFrom.configMapKeyRef.name | string | `"cluster-name"` |  |
| gateway.extraEnvs[2].name | string | `"OBSERVE_CLUSTER_UID"` |  |
| gateway.extraEnvs[2].valueFrom.configMapKeyRef.key | string | `"id"` |  |
| gateway.extraEnvs[2].valueFrom.configMapKeyRef.name | string | `"cluster-info"` |  |
| gateway.extraEnvs[3].name | string | `"K8S_NODE_NAME"` |  |
| gateway.extraEnvs[3].valueFrom.fieldRef.fieldPath | string | `"spec.nodeName"` |  |
| gateway.extraEnvs[4].name | string | `"TOKEN"` |  |
| gateway.extraEnvs[4].valueFrom.secretKeyRef.key | string | `"OBSERVE_TOKEN"` |  |
| gateway.extraEnvs[4].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| gateway.extraEnvs[4].valueFrom.secretKeyRef.optional | bool | `true` |  |
| gateway.extraVolumeMounts[0].mountPath | string | `"/observe-agent-conf"` |  |
| gateway.extraVolumeMounts[0].name | string | `"observe-agent-deployment-config"` |  |
| gateway.extraVolumes[0].configMap.defaultMode | int | `420` |  |
| gateway.extraVolumes[0].configMap.items[0].key | string | `"relay"` |  |
| gateway.extraVolumes[0].configMap.items[0].path | string | `"observe-agent.yaml"` |  |
| gateway.extraVolumes[0].configMap.name | string | `"observe-agent"` |  |
| gateway.extraVolumes[0].name | string | `"observe-agent-deployment-config"` |  |
| gateway.image | object | `{"pullPolicy":"IfNotPresent","repository":"observeinc/observe-agent","tag":"2.20.0"}` | --------------------------------------- # Same for each deployment/daemonset      # |
| gateway.initContainers[0].env[0].name | string | `"NAMESPACE"` |  |
| gateway.initContainers[0].env[0].valueFrom.fieldRef.fieldPath | string | `"metadata.namespace"` |  |
| gateway.initContainers[0].image | string | `"observeinc/kube-cluster-info:v0.11.14"` |  |
| gateway.initContainers[0].imagePullPolicy | string | `"Always"` |  |
| gateway.initContainers[0].name | string | `"kube-cluster-info"` |  |
| gateway.livenessProbe.httpGet.path | string | `"/status"` |  |
| gateway.livenessProbe.httpGet.port | int | `13133` |  |
| gateway.livenessProbe.initialDelaySeconds | int | `30` |  |
| gateway.livenessProbe.periodSeconds | int | `5` |  |
| gateway.mode | string | `"deployment"` |  |
| gateway.nameOverride | string | `"gateway"` | --------------------------------------- # Different for each deployment/daemonset # |
| gateway.namespaceOverride | string | `"observe"` |  |
| gateway.networkPolicy.allowIngressFrom[0].podSelector.matchLabels."app.kubernetes.io/name" | string | `"forwarder"` |  |
| gateway.networkPolicy.egressRules[0] | object | `{}` |  |
| gateway.networkPolicy.enabled | bool | `true` |  |
| gateway.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| gateway.podAnnotations.observe_monitor_port | string | `"8888"` |  |
| gateway.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| gateway.podAnnotations.observe_monitor_scrape | string | `"true"` |  |
| gateway.podAnnotations.observeinc_com_scrape | string | `"false"` |  |
| gateway.ports.metrics.containerPort | int | `8888` |  |
| gateway.ports.metrics.enabled | bool | `true` |  |
| gateway.ports.metrics.protocol | string | `"TCP"` |  |
| gateway.ports.metrics.servicePort | int | `8888` |  |
| gateway.readinessProbe.httpGet.path | string | `"/status"` |  |
| gateway.readinessProbe.httpGet.port | int | `13133` |  |
| gateway.readinessProbe.initialDelaySeconds | int | `30` |  |
| gateway.readinessProbe.periodSeconds | int | `5` |  |
| gateway.replicaCount | int | `3` | The number of pods to use for the gateway deployment. |
| gateway.resources.limits.memory | string | `"768Mi"` |  |
| gateway.resources.requests.cpu | string | `"300m"` |  |
| gateway.resources.requests.memory | string | `"768Mi"` |  |
| gateway.service.enabled | bool | `true` |  |
| gateway.service.type | string | `"ClusterIP"` |  |
| gateway.serviceAccount.create | bool | `false` |  |
| gateway.serviceAccount.name | string | `"observe-agent-service-account"` |  |
| gateway.tolerations | list | `[]` |  |
| gatewayDeployment.adaptiveTailSampling.config | object | `{"rules":[{"conditions":["span.status.code == STATUS_CODE_ERROR"],"name":"retain-all-errors","sampler":{"type":"always_sample"}},{"name":"default-adaptive-percentage","sampler":{"fingerprint_attributes":["root.resource.attributes[\"service.name\"]","root.span.attributes[\"http.route\"]","root.span.attributes[\"observe.status_code\"]"],"goal_percentage":10,"type":"adaptive_percentage"}}]}` | Full configuration for the adaptive tail sampling processor. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/adaptivetailsamplingprocessor#configuration |
| gatewayDeployment.adaptiveTailSampling.config.rules | list | `[{"conditions":["span.status.code == STATUS_CODE_ERROR"],"name":"retain-all-errors","sampler":{"type":"always_sample"}},{"name":"default-adaptive-percentage","sampler":{"fingerprint_attributes":["root.resource.attributes[\"service.name\"]","root.span.attributes[\"http.route\"]","root.span.attributes[\"observe.status_code\"]"],"goal_percentage":10,"type":"adaptive_percentage"}}]` | Ordered first-match list of sampling rules to apply. A rule with no conditions acts as a catch-all. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/adaptivetailsamplingprocessor#rules |
| gatewayDeployment.adaptiveTailSampling.enabled | bool | `false` | Whether to enable adaptive tail sampling using the `adaptive_tail_sampling` processor (alpha, requires Observe Agent >= v2.20.0). Sampling will only occur if the gateway deployment is enabled. Cannot be combined with `gatewayDeployment.traceSampling.enabled`. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/adaptivetailsamplingprocessor#adaptive-tail-sampling-processor |
| gatewayDeployment.enabled | bool | `false` | Whether to enable the gateway deployment. The gateway is responsible for sampling and traces before sending them to Observe. |
| gatewayDeployment.traceSampling.config | object | `{"policies":[{"name":"retain-all-errors","status_code":{"status_codes":["ERROR"]},"type":"status_code"},{"name":"sample-probabilistically-10-percent","probabilistic":{"sampling_percentage":10},"type":"probabilistic"}]}` | Full configuration for the tail sampling processor. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/tailsamplingprocessor |
| gatewayDeployment.traceSampling.config.policies | list | `[{"name":"retain-all-errors","status_code":{"status_codes":["ERROR"]},"type":"status_code"},{"name":"sample-probabilistically-10-percent","probabilistic":{"sampling_percentage":10},"type":"probabilistic"}]` | List of sampling policies to apply. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/tailsamplingprocessor#a-practical-example |
| gatewayDeployment.traceSampling.enabled | bool | `true` | Whether to enable trace sampling. Sampling will only occur if the gateway deployment is enabled. Cannot be combined with `gatewayDeployment.adaptiveTailSampling.enabled`. See https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/tailsamplingprocessor#tail-sampling-processor |
| monitor.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key | string | `"observeinc.com/unschedulable"` |  |
| monitor.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator | string | `"DoesNotExist"` |  |
| monitor.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].key | string | `"kubernetes.io/os"` |  |
| monitor.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].operator | string | `"NotIn"` |  |
| monitor.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].values[0] | string | `"windows"` |  |
| monitor.clusterRole.create | bool | `false` |  |
| monitor.clusterRole.name | string | `"observe-agent-cluster-role"` |  |
| monitor.command.extraArgs[0] | string | `"start"` |  |
| monitor.command.extraArgs[1] | string | `"--observe-config=/observe-agent-conf/observe-agent.yaml"` |  |
| monitor.command.extraArgs[2] | string | `"--config=/conf/relay.yaml"` |  |
| monitor.command.extraArgs[3] | string | `"--feature-gates=+exporter.prometheusremotewritexporter.EnableMultipleWorkers"` |  |
| monitor.command.name | string | `"observe-agent"` |  |
| monitor.configMap.create | bool | `false` |  |
| monitor.configMap.existingName | string | `"monitor"` |  |
| monitor.extraEnvsFrom | list | `[]` |  |
| monitor.extraEnvs[0].name | string | `"OTEL_K8S_POD_UID"` |  |
| monitor.extraEnvs[0].valueFrom.fieldRef.fieldPath | string | `"metadata.uid"` |  |
| monitor.extraEnvs[1].name | string | `"OBSERVE_CLUSTER_NAME"` |  |
| monitor.extraEnvs[1].valueFrom.configMapKeyRef.key | string | `"name"` |  |
| monitor.extraEnvs[1].valueFrom.configMapKeyRef.name | string | `"cluster-name"` |  |
| monitor.extraEnvs[2].name | string | `"OBSERVE_CLUSTER_UID"` |  |
| monitor.extraEnvs[2].valueFrom.configMapKeyRef.key | string | `"id"` |  |
| monitor.extraEnvs[2].valueFrom.configMapKeyRef.name | string | `"cluster-info"` |  |
| monitor.extraEnvs[3].name | string | `"TOKEN"` |  |
| monitor.extraEnvs[3].valueFrom.secretKeyRef.key | string | `"OBSERVE_TOKEN"` |  |
| monitor.extraEnvs[3].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| monitor.extraEnvs[3].valueFrom.secretKeyRef.optional | bool | `true` |  |
| monitor.extraVolumeMounts[0].mountPath | string | `"/observe-agent-conf"` |  |
| monitor.extraVolumeMounts[0].name | string | `"observe-agent-deployment-config"` |  |
| monitor.extraVolumes[0].configMap.defaultMode | int | `420` |  |
| monitor.extraVolumes[0].configMap.items[0].key | string | `"relay"` |  |
| monitor.extraVolumes[0].configMap.items[0].path | string | `"observe-agent.yaml"` |  |
| monitor.extraVolumes[0].configMap.name | string | `"observe-agent"` |  |
| monitor.extraVolumes[0].name | string | `"observe-agent-deployment-config"` |  |
| monitor.image | object | `{"pullPolicy":"IfNotPresent","repository":"observeinc/observe-agent","tag":"2.20.0"}` | --------------------------------------- # Same for each deployment/daemonset      # |
| monitor.initContainers[0].env[0].name | string | `"NAMESPACE"` |  |
| monitor.initContainers[0].env[0].valueFrom.fieldRef.fieldPath | string | `"metadata.namespace"` |  |
| monitor.initContainers[0].image | string | `"observeinc/kube-cluster-info:v0.11.14"` |  |
| monitor.initContainers[0].imagePullPolicy | string | `"Always"` |  |
| monitor.initContainers[0].name | string | `"kube-cluster-info"` |  |
| monitor.livenessProbe.httpGet.path | string | `"/status"` |  |
| monitor.livenessProbe.httpGet.port | int | `13133` |  |
| monitor.livenessProbe.initialDelaySeconds | int | `30` |  |
| monitor.livenessProbe.periodSeconds | int | `5` |  |
| monitor.mode | string | `"deployment"` |  |
| monitor.nameOverride | string | `"monitor"` | --------------------------------------- # Different for each deployment/daemonset # |
| monitor.namespaceOverride | string | `"observe"` |  |
| monitor.networkPolicy.egressRules[0] | object | `{}` |  |
| monitor.networkPolicy.enabled | bool | `true` |  |
| monitor.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| monitor.podAnnotations.observe_monitor_port | string | `"8888"` |  |
| monitor.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| monitor.podAnnotations.observe_monitor_scrape | string | `"false"` |  |
| monitor.podAnnotations.observeinc_com_scrape | string | `"false"` |  |
| monitor.ports.metrics.containerPort | int | `8888` |  |
| monitor.ports.metrics.enabled | bool | `true` |  |
| monitor.ports.metrics.protocol | string | `"TCP"` |  |
| monitor.ports.metrics.servicePort | int | `8888` |  |
| monitor.readinessProbe.httpGet.path | string | `"/status"` |  |
| monitor.readinessProbe.httpGet.port | int | `13133` |  |
| monitor.readinessProbe.initialDelaySeconds | int | `30` |  |
| monitor.readinessProbe.periodSeconds | int | `5` |  |
| monitor.resources.limits.memory | string | `"256Mi"` |  |
| monitor.resources.requests.cpu | string | `"150m"` |  |
| monitor.resources.requests.memory | string | `"256Mi"` |  |
| monitor.serviceAccount.create | bool | `false` |  |
| monitor.serviceAccount.name | string | `"observe-agent-service-account"` |  |
| monitor.tolerations | list | `[]` |  |
| node-logs-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key | string | `"observeinc.com/unschedulable"` |  |
| node-logs-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator | string | `"DoesNotExist"` |  |
| node-logs-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].key | string | `"kubernetes.io/os"` |  |
| node-logs-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].operator | string | `"NotIn"` |  |
| node-logs-metrics.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].values[0] | string | `"windows"` |  |
| node-logs-metrics.clusterRole.create | bool | `false` |  |
| node-logs-metrics.clusterRole.name | string | `"observe-agent-cluster-role"` |  |
| node-logs-metrics.command.extraArgs[0] | string | `"start"` |  |
| node-logs-metrics.command.extraArgs[1] | string | `"--observe-config=/observe-agent-conf/observe-agent.yaml"` |  |
| node-logs-metrics.command.extraArgs[2] | string | `"--config=/conf/relay.yaml"` |  |
| node-logs-metrics.command.extraArgs[3] | string | `"--feature-gates=+exporter.prometheusremotewritexporter.EnableMultipleWorkers,-receiver.kubeletstats.cpuUsageScrapeBased"` |  |
| node-logs-metrics.command.name | string | `"observe-agent"` |  |
| node-logs-metrics.configMap.create | bool | `false` |  |
| node-logs-metrics.configMap.existingName | string | `"node-logs-metrics"` |  |
| node-logs-metrics.extraEnvsFrom | list | `[]` |  |
| node-logs-metrics.extraEnvs[0].name | string | `"OTEL_K8S_POD_UID"` |  |
| node-logs-metrics.extraEnvs[0].valueFrom.fieldRef.fieldPath | string | `"metadata.uid"` |  |
| node-logs-metrics.extraEnvs[1].name | string | `"OBSERVE_CLUSTER_NAME"` |  |
| node-logs-metrics.extraEnvs[1].valueFrom.configMapKeyRef.key | string | `"name"` |  |
| node-logs-metrics.extraEnvs[1].valueFrom.configMapKeyRef.name | string | `"cluster-name"` |  |
| node-logs-metrics.extraEnvs[2].name | string | `"OBSERVE_CLUSTER_UID"` |  |
| node-logs-metrics.extraEnvs[2].valueFrom.configMapKeyRef.key | string | `"id"` |  |
| node-logs-metrics.extraEnvs[2].valueFrom.configMapKeyRef.name | string | `"cluster-info"` |  |
| node-logs-metrics.extraEnvs[3].name | string | `"K8S_NODE_NAME"` |  |
| node-logs-metrics.extraEnvs[3].valueFrom.fieldRef.fieldPath | string | `"spec.nodeName"` |  |
| node-logs-metrics.extraEnvs[4].name | string | `"K8S_NODE_IP"` |  |
| node-logs-metrics.extraEnvs[4].valueFrom.fieldRef.fieldPath | string | `"status.hostIP"` |  |
| node-logs-metrics.extraEnvs[5].name | string | `"TOKEN"` |  |
| node-logs-metrics.extraEnvs[5].valueFrom.secretKeyRef.key | string | `"OBSERVE_TOKEN"` |  |
| node-logs-metrics.extraEnvs[5].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| node-logs-metrics.extraEnvs[5].valueFrom.secretKeyRef.optional | bool | `true` |  |
| node-logs-metrics.extraEnvs[6].name | string | `"TRACES_TOKEN"` |  |
| node-logs-metrics.extraEnvs[6].valueFrom.secretKeyRef.key | string | `"TRACES_TOKEN"` |  |
| node-logs-metrics.extraEnvs[6].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| node-logs-metrics.extraEnvs[6].valueFrom.secretKeyRef.optional | bool | `true` |  |
| node-logs-metrics.extraVolumeMounts[0].mountPath | string | `"/observe-agent-conf"` |  |
| node-logs-metrics.extraVolumeMounts[0].name | string | `"observe-agent-deployment-config"` |  |
| node-logs-metrics.extraVolumeMounts[1].mountPath | string | `"/var/log/pods"` |  |
| node-logs-metrics.extraVolumeMounts[1].name | string | `"varlogpods"` |  |
| node-logs-metrics.extraVolumeMounts[1].readOnly | bool | `true` |  |
| node-logs-metrics.extraVolumeMounts[2].mountPath | string | `"/var/lib/docker/containers"` |  |
| node-logs-metrics.extraVolumeMounts[2].name | string | `"varlibdockercontainers"` |  |
| node-logs-metrics.extraVolumeMounts[2].readOnly | bool | `true` |  |
| node-logs-metrics.extraVolumeMounts[3].mountPath | string | `"/var/lib/otelcol"` |  |
| node-logs-metrics.extraVolumeMounts[3].name | string | `"varlibotelcol"` |  |
| node-logs-metrics.extraVolumeMounts[4].mountPath | string | `"/hostfs"` |  |
| node-logs-metrics.extraVolumeMounts[4].mountPropagation | string | `"HostToContainer"` |  |
| node-logs-metrics.extraVolumeMounts[4].name | string | `"hostfs"` |  |
| node-logs-metrics.extraVolumeMounts[4].readOnly | bool | `true` |  |
| node-logs-metrics.extraVolumes[0].configMap.defaultMode | int | `420` |  |
| node-logs-metrics.extraVolumes[0].configMap.items[0].key | string | `"relay"` |  |
| node-logs-metrics.extraVolumes[0].configMap.items[0].path | string | `"observe-agent.yaml"` |  |
| node-logs-metrics.extraVolumes[0].configMap.name | string | `"observe-agent"` |  |
| node-logs-metrics.extraVolumes[0].name | string | `"observe-agent-deployment-config"` |  |
| node-logs-metrics.extraVolumes[1].hostPath.path | string | `"/var/log/pods"` |  |
| node-logs-metrics.extraVolumes[1].name | string | `"varlogpods"` |  |
| node-logs-metrics.extraVolumes[2].hostPath.path | string | `"/var/lib/docker/containers"` |  |
| node-logs-metrics.extraVolumes[2].name | string | `"varlibdockercontainers"` |  |
| node-logs-metrics.extraVolumes[3].hostPath.path | string | `"/var/lib/otelcol"` |  |
| node-logs-metrics.extraVolumes[3].hostPath.type | string | `"DirectoryOrCreate"` |  |
| node-logs-metrics.extraVolumes[3].name | string | `"varlibotelcol"` |  |
| node-logs-metrics.extraVolumes[4].hostPath.path | string | `"/"` |  |
| node-logs-metrics.extraVolumes[4].name | string | `"hostfs"` |  |
| node-logs-metrics.image | object | `{"pullPolicy":"IfNotPresent","repository":"observeinc/observe-agent","tag":"2.20.0"}` | --------------------------------------- # Same for each deployment/daemonset      # |
| node-logs-metrics.initContainers[0].env[0].name | string | `"NAMESPACE"` |  |
| node-logs-metrics.initContainers[0].env[0].valueFrom.fieldRef.fieldPath | string | `"metadata.namespace"` |  |
| node-logs-metrics.initContainers[0].image | string | `"observeinc/kube-cluster-info:v0.11.14"` |  |
| node-logs-metrics.initContainers[0].imagePullPolicy | string | `"Always"` |  |
| node-logs-metrics.initContainers[0].name | string | `"kube-cluster-info"` |  |
| node-logs-metrics.livenessProbe.httpGet.path | string | `"/status"` |  |
| node-logs-metrics.livenessProbe.httpGet.port | int | `13133` |  |
| node-logs-metrics.livenessProbe.initialDelaySeconds | int | `30` |  |
| node-logs-metrics.livenessProbe.periodSeconds | int | `5` |  |
| node-logs-metrics.mode | string | `"daemonset"` |  |
| node-logs-metrics.nameOverride | string | `"node-logs-metrics"` | --------------------------------------- # Different for each deployment/daemonset # |
| node-logs-metrics.namespaceOverride | string | `"observe"` |  |
| node-logs-metrics.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| node-logs-metrics.podAnnotations.observe_monitor_port | string | `"8888"` |  |
| node-logs-metrics.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| node-logs-metrics.podAnnotations.observe_monitor_scrape | string | `"true"` |  |
| node-logs-metrics.podAnnotations.observeinc_com_scrape | string | `"false"` |  |
| node-logs-metrics.ports.jaeger-compact.enabled | bool | `false` |  |
| node-logs-metrics.ports.jaeger-grpc.enabled | bool | `false` |  |
| node-logs-metrics.ports.jaeger-thrift.enabled | bool | `false` |  |
| node-logs-metrics.ports.metrics.containerPort | int | `8888` |  |
| node-logs-metrics.ports.metrics.enabled | bool | `true` |  |
| node-logs-metrics.ports.metrics.protocol | string | `"TCP"` |  |
| node-logs-metrics.ports.metrics.servicePort | int | `8888` |  |
| node-logs-metrics.ports.otlp-http.enabled | bool | `false` |  |
| node-logs-metrics.ports.otlp.enabled | bool | `false` |  |
| node-logs-metrics.ports.zipkin.enabled | bool | `false` |  |
| node-logs-metrics.readinessProbe.httpGet.path | string | `"/status"` |  |
| node-logs-metrics.readinessProbe.httpGet.port | int | `13133` |  |
| node-logs-metrics.readinessProbe.initialDelaySeconds | int | `30` |  |
| node-logs-metrics.readinessProbe.periodSeconds | int | `5` |  |
| node-logs-metrics.resources.limits.memory | string | `"512Mi"` |  |
| node-logs-metrics.resources.requests.cpu | string | `"250m"` |  |
| node-logs-metrics.resources.requests.memory | string | `"512Mi"` |  |
| node-logs-metrics.securityContext.runAsGroup | int | `0` |  |
| node-logs-metrics.securityContext.runAsUser | int | `0` |  |
| node-logs-metrics.serviceAccount.create | bool | `false` |  |
| node-logs-metrics.serviceAccount.name | string | `"observe-agent-service-account"` |  |
| node-logs-metrics.tolerations | list | `[]` |  |
| node.containers.logs.autoMultilineDetection | bool | `false` | Enable automatic detection of multiline logs that start with a timestamp. Cannot be combined with multiline config block. Examples of supported timestamp formats: `2025-03-28 13:45:30`, `2025-03-28T14:33:53.743350Z`, `Jul 15 15:16:01`, `2025/05/16 19:46:15` |
| node.containers.logs.enabled | bool | `true` |  |
| node.containers.logs.exclude | string | `"[\"**/*.gz\", \"**/*.tmp\"]"` |  |
| node.containers.logs.include | string | `"[\"/var/log/pods/*/*/*.log\", \"/var/log/pods/*/*/*.log.*\"]"` |  |
| node.containers.logs.lookbackPeriod | string | `"24h"` |  |
| node.containers.logs.maxLogSize | string | `"1024kb"` |  |
| node.containers.logs.multiline | string | `nil` | Multiline config block. Cannot be combined with automatic multiline detection. For more information see https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/receiver/filelogreceiver/README.md#multiline-configuration |
| node.containers.logs.retryOnFailure.enabled | bool | `true` |  |
| node.containers.logs.retryOnFailure.initialInterval | string | `"1s"` |  |
| node.containers.logs.retryOnFailure.maxElapsedTime | string | `"5m"` |  |
| node.containers.logs.retryOnFailure.maxInterval | string | `"30s"` |  |
| node.containers.logs.startAt | string | `"end"` |  |
| node.containers.metrics.enabled | bool | `true` |  |
| node.containers.metrics.interval | string | `"60s"` |  |
| node.enabled | bool | `true` | Enables the node-logs-metrics agent daemonset for collection of node logs and metrics. The nodes on which metrics and logs are collected can be configured via `affinity` in the `node-logs-metrics` section below. This should be set to false to disable the node-log-metrics daemonset when running in a serverless environment (ex: EKS Fargate). |
| node.forwarder.enabled | bool | `true` |  |
| node.forwarder.logs.enabled | bool | `true` |  |
| node.forwarder.metrics.convertCumulativeToDelta | bool | `false` | Converts cumulative metrics to delta metrics; all OTel metrics should be sent to Observe with temporality delta for the best experience. |
| node.forwarder.metrics.enabled | bool | `true` |  |
| node.forwarder.metrics.outputFormat | string | `"prometheus"` | The format of the outbound metrics from the forwarder to Observe. Valid values are "prometheus" and "otel" |
| node.forwarder.traces.enabled | bool | `true` |  |
| node.forwarder.traces.maxSpanDuration | string | `"1h"` | The max span duration to be considered by the agent, or "none" for no limit. Any span over this limit will be dropped. Durations must be a number with a valid time unit: https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/pkg/ottl/ottlfuncs/README.md#duration |
| node.kubeletstats.useNodeIp | bool | `false` |  |
| node.metrics.cadvisor.enabled | bool | `false` |  |
| node.metrics.cadvisor.separate_pipeline | bool | `true` | Keep cadvisor and pod-metrics in separate OTel receivers/pipelines (legacy behavior). Set false to share one receiver + pipeline; required to be false when application.prometheusScrape.targetAllocator.enabled=true. |
| node.metrics.enabled | bool | `true` |  |
| node.metrics.fileSystem.excludeMountPoints | string | `"[\"/dev/*\",\"/proc/*\",\"/sys/*\",\"/run/k3s/containerd/*\",\"/var/lib/docker/*\",\"/var/lib/kubelet/*\",\"/snap/*\"]"` |  |
| node.metrics.fileSystem.rootPath | string | `"/hostfs"` |  |
| node.metrics.interval | string | `"60s"` |  |
| nodeless.enabled | bool | `false` | Enables nodeless mode. Nodeless mode is intended for environments where daemonsets are not supported. See https://docs.observeinc.com/docs/deploy-to-a-serverless-kubernetes-cluster for details on setup required. |
| nodeless.hostingPlatform | string | `""` | The hosting platform for the nodeless mode. Valid values are "fargate". |
| nodeless.logs.autoMultilineDetection | bool | `false` | Enable automatic detection of multiline logs that start with a timestamp. Cannot be combined with multiline config block. Examples of supported timestamp formats: `2025-03-28 13:45:30`, `2025-03-28T14:33:53.743350Z`, `Jul 15 15:16:01`, `2025/05/16 19:46:15` |
| nodeless.logs.containerNameFromFile | bool | `false` | If true, the container name will be extracted from the log file path. If false, the container name will be the first (non-sidecar) container in the pod. |
| nodeless.logs.enabled | bool | `false` | Enables log collection in nodeless mode. |
| nodeless.logs.exclude | string | `"[\"**/*.gz\", \"**/*.tmp\"]"` |  |
| nodeless.logs.include | string | `"[\"/applogs/**/*.log\", \"/applogs/**/*.log.*\"]"` |  |
| nodeless.logs.lookbackPeriod | string | `"24h"` |  |
| nodeless.logs.multiline | string | `nil` | Multiline config block. Cannot be combined with automatic multiline detection. For more information see https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/receiver/filelogreceiver/README.md#multiline-configuration |
| nodeless.logs.retryOnFailure.enabled | bool | `true` |  |
| nodeless.logs.retryOnFailure.initialInterval | string | `"1s"` |  |
| nodeless.logs.retryOnFailure.maxElapsedTime | string | `"5m"` |  |
| nodeless.logs.retryOnFailure.maxInterval | string | `"30s"` |  |
| nodeless.logs.startAt | string | `"end"` |  |
| nodeless.metrics.enabled | bool | `false` | Enables metric collection in nodeless mode. |
| nodeless.serviceAccounts | object | `{}` | A map of namespaces to lists of service accounts. If you provide service accounts here we will attach a cluster role and binding granting the service accounts permission to the relevant Kubernetes APIs needed to collect metrics. If empty, you will need to manually grant the service accounts the necessary permissions. Example:   serviceAccounts:     default: ["app1-sa", "app2-sa"]     fargate-ns: ["fargate-app-sa"] |
| observe.collectionEndpoint.value | string | `""` |  |
| observe.entityToken.create | bool | `false` |  |
| observe.entityToken.use | bool | `false` |  |
| observe.entityToken.value | string | `""` |  |
| observe.token.create | bool | `false` |  |
| observe.token.value | string | `""` |  |
| observe.traceToken.create | bool | `false` |  |
| observe.traceToken.value | string | `""` |  |
| prometheus-scraper.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].key | string | `"observeinc.com/unschedulable"` |  |
| prometheus-scraper.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[0].operator | string | `"DoesNotExist"` |  |
| prometheus-scraper.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].key | string | `"kubernetes.io/os"` |  |
| prometheus-scraper.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].operator | string | `"NotIn"` |  |
| prometheus-scraper.affinity.nodeAffinity.requiredDuringSchedulingIgnoredDuringExecution.nodeSelectorTerms[0].matchExpressions[1].values[0] | string | `"windows"` |  |
| prometheus-scraper.clusterRole.create | bool | `false` |  |
| prometheus-scraper.clusterRole.name | string | `"observe-agent-cluster-role"` |  |
| prometheus-scraper.command.extraArgs[0] | string | `"start"` |  |
| prometheus-scraper.command.extraArgs[1] | string | `"--observe-config=/observe-agent-conf/observe-agent.yaml"` |  |
| prometheus-scraper.command.extraArgs[2] | string | `"--config=/conf/relay.yaml"` |  |
| prometheus-scraper.command.extraArgs[3] | string | `"--feature-gates=+exporter.prometheusremotewritexporter.EnableMultipleWorkers"` |  |
| prometheus-scraper.command.name | string | `"observe-agent"` |  |
| prometheus-scraper.configMap.create | bool | `false` |  |
| prometheus-scraper.configMap.existingName | string | `"prometheus-scraper"` |  |
| prometheus-scraper.extraEnvsFrom | list | `[]` |  |
| prometheus-scraper.extraEnvs[0].name | string | `"OTEL_K8S_POD_UID"` |  |
| prometheus-scraper.extraEnvs[0].valueFrom.fieldRef.fieldPath | string | `"metadata.uid"` |  |
| prometheus-scraper.extraEnvs[1].name | string | `"OBSERVE_CLUSTER_NAME"` |  |
| prometheus-scraper.extraEnvs[1].valueFrom.configMapKeyRef.key | string | `"name"` |  |
| prometheus-scraper.extraEnvs[1].valueFrom.configMapKeyRef.name | string | `"cluster-name"` |  |
| prometheus-scraper.extraEnvs[2].name | string | `"OBSERVE_CLUSTER_UID"` |  |
| prometheus-scraper.extraEnvs[2].valueFrom.configMapKeyRef.key | string | `"id"` |  |
| prometheus-scraper.extraEnvs[2].valueFrom.configMapKeyRef.name | string | `"cluster-info"` |  |
| prometheus-scraper.extraEnvs[3].name | string | `"TOKEN"` |  |
| prometheus-scraper.extraEnvs[3].valueFrom.secretKeyRef.key | string | `"OBSERVE_TOKEN"` |  |
| prometheus-scraper.extraEnvs[3].valueFrom.secretKeyRef.name | string | `"agent-credentials"` |  |
| prometheus-scraper.extraEnvs[3].valueFrom.secretKeyRef.optional | bool | `true` |  |
| prometheus-scraper.extraVolumeMounts[0].mountPath | string | `"/observe-agent-conf"` |  |
| prometheus-scraper.extraVolumeMounts[0].name | string | `"observe-agent-deployment-config"` |  |
| prometheus-scraper.extraVolumes[0].configMap.defaultMode | int | `420` |  |
| prometheus-scraper.extraVolumes[0].configMap.items[0].key | string | `"relay"` |  |
| prometheus-scraper.extraVolumes[0].configMap.items[0].path | string | `"observe-agent.yaml"` |  |
| prometheus-scraper.extraVolumes[0].configMap.name | string | `"observe-agent"` |  |
| prometheus-scraper.extraVolumes[0].name | string | `"observe-agent-deployment-config"` |  |
| prometheus-scraper.image | object | `{"pullPolicy":"IfNotPresent","repository":"observeinc/observe-agent","tag":"2.20.0"}` | --------------------------------------- # Same for each deployment/daemonset      # |
| prometheus-scraper.initContainers[0].env[0].name | string | `"NAMESPACE"` |  |
| prometheus-scraper.initContainers[0].env[0].valueFrom.fieldRef.fieldPath | string | `"metadata.namespace"` |  |
| prometheus-scraper.initContainers[0].image | string | `"observeinc/kube-cluster-info:v0.11.14"` |  |
| prometheus-scraper.initContainers[0].imagePullPolicy | string | `"Always"` |  |
| prometheus-scraper.initContainers[0].name | string | `"kube-cluster-info"` |  |
| prometheus-scraper.livenessProbe.httpGet.path | string | `"/status"` |  |
| prometheus-scraper.livenessProbe.httpGet.port | int | `13133` |  |
| prometheus-scraper.livenessProbe.initialDelaySeconds | int | `30` |  |
| prometheus-scraper.livenessProbe.periodSeconds | int | `5` |  |
| prometheus-scraper.mode | string | `"deployment"` |  |
| prometheus-scraper.nameOverride | string | `"prometheus-scraper"` | --------------------------------------- # Different for each deployment/daemonset # |
| prometheus-scraper.namespaceOverride | string | `"observe"` |  |
| prometheus-scraper.networkPolicy.egressRules[0] | object | `{}` |  |
| prometheus-scraper.networkPolicy.enabled | bool | `true` |  |
| prometheus-scraper.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| prometheus-scraper.podAnnotations.observe_monitor_port | string | `"8888"` |  |
| prometheus-scraper.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| prometheus-scraper.podAnnotations.observe_monitor_scrape | string | `"true"` |  |
| prometheus-scraper.podAnnotations.observeinc_com_scrape | string | `"false"` |  |
| prometheus-scraper.ports.metrics.containerPort | int | `8888` |  |
| prometheus-scraper.ports.metrics.enabled | bool | `true` |  |
| prometheus-scraper.ports.metrics.protocol | string | `"TCP"` |  |
| prometheus-scraper.ports.metrics.servicePort | int | `8888` |  |
| prometheus-scraper.readinessProbe.httpGet.path | string | `"/status"` |  |
| prometheus-scraper.readinessProbe.httpGet.port | int | `13133` |  |
| prometheus-scraper.readinessProbe.initialDelaySeconds | int | `30` |  |
| prometheus-scraper.readinessProbe.periodSeconds | int | `5` |  |
| prometheus-scraper.replicaCount | int | `1` | Number of prometheus-scraper pods. Honored only when independentDeployment=true. Above 1 requires targetAllocator.enabled=true; the chart fails to render otherwise (multiple replicas without TA each scrape every target and emit duplicates). |
| prometheus-scraper.resources.limits.memory | string | `"512Mi"` |  |
| prometheus-scraper.resources.requests.cpu | string | `"250m"` |  |
| prometheus-scraper.resources.requests.memory | string | `"512Mi"` |  |
| prometheus-scraper.serviceAccount.create | bool | `false` |  |
| prometheus-scraper.serviceAccount.name | string | `"observe-agent-service-account"` |  |
| prometheus-scraper.tolerations | list | `[]` |  |
| prometheus-ta.configMap.create | bool | `false` |  |
| prometheus-ta.configMap.existingName | string | `"prometheus-ta"` |  |
| prometheus-ta.namespaceOverride | string | `"observe"` |  |
| prometheus-ta.targetAllocator.podAnnotations.observe_monitor_path | string | `"/metrics"` |  |
| prometheus-ta.targetAllocator.podAnnotations.observe_monitor_port | string | `"8080"` |  |
| prometheus-ta.targetAllocator.podAnnotations.observe_monitor_purpose | string | `"observecollection"` |  |
| prometheus-ta.targetAllocator.podAnnotations.observe_monitor_scrape | string | `"true"` |  |
| prometheus-ta.targetAllocator.resources.limits.memory | string | `"256Mi"` |  |
| prometheus-ta.targetAllocator.resources.requests.cpu | string | `"50m"` |  |
| prometheus-ta.targetAllocator.resources.requests.memory | string | `"256Mi"` |  |
| serviceAccount | object | `{"annotations":{},"create":true,"name":"observe-agent-service-account"}` | Configuration for the ServiceAccount used by all agent components. |
| serviceAccount.annotations | object | `{}` | Annotations to add to the ServiceAccount (only applied when create: true). Example for IRSA:   eks.amazonaws.com/role-arn: arn:aws:iam::123456789012:role/my-role |
| serviceAccount.create | bool | `true` | If true, the chart creates the ServiceAccount. Set to false to use a pre-existing ServiceAccount (e.g., one already annotated for IRSA). When false, ensure the named ServiceAccount exists in the target namespace before installing the chart. |
| serviceAccount.name | string | `"observe-agent-service-account"` | Name of the ServiceAccount to create or use. If you change this, also update serviceAccount.name in each sub-chart section below (cluster-events, cluster-metrics, node-logs-metrics, prometheus-scraper, monitor, forwarder, gateway) so that pod specs reference the correct ServiceAccount. |

----------------------------------------------
Autogenerated from chart metadata using [helm-docs v1.15.1](https://github.com/norwoodj/helm-docs/releases/v1.15.1)
