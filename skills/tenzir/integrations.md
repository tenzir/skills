---
title: "Integration Catalog"
description: "The full matrix of integrations connecting Tenzir with security, cloud, data, and operations tools, including planned ones without a dedicated page."
canonical: https://tenzir.com/product/integrations
source: https://tenzir.com/product/integrations.md
section: "Integrations"
---

# Integration Catalog

> The full matrix of integrations connecting Tenzir with security, cloud, data, and operations tools, including planned ones without a dedicated page.

## AI & Agents

- [Anthropic Claude Code](integrations/anthropic.md): Turn coding agent activity into OCSF security telemetry: commands, files, tools, and who approved them. Status: available. Subcategory: Coding Agents.
- [OpenAI Codex](integrations/openai.md): Turn coding agent activity into OCSF security telemetry: commands, files, sandbox verdicts, and model traffic. Status: available. Subcategory: Coding Agents.

## Application Security

- [Checkmarx](integrations.md): Provides static application security testing results and vulnerability data. Status: planned. Subcategory: Application Security Testing.
- [Snyk](integrations.md): Provides findings for vulnerabilities in code, open source dependencies, and containers. Status: planned. Subcategory: Software Composition Analysis.
- [Veracode](integrations.md): Provides application security testing results and vulnerability findings. Status: planned. Subcategory: Application Security Testing.

## Business Applications

- [Box](integrations.md): Provides event logs for user and admin activity related to content and sharing. Status: planned. Subcategory: File Sharing.
- [Confluence](integrations.md): Provides audit logs for space, page, and permission changes. Status: planned. Subcategory: Knowledge Base.
- [Dropbox](integrations.md): Provides audit logs for team activity, including file access and sharing. Status: planned. Subcategory: File Sharing.
- [Google Workspace](integrations.md): Provides audit logs for user and admin activity across Gmail, Drive, etc. Status: planned. Subcategory: Productivity Suite.
- [Jira](integrations.md): Provides audit logs for project settings, permissions, and issue changes. Status: planned. Subcategory: Project Management.
- [Microsoft 365 / Office 365](integrations/microsoft/365.md): Collect unified audit logs for activity across Exchange, SharePoint, Microsoft Entra ID, Teams, and other Microsoft 365 services. Status: available. Subcategory: Productivity Suite.
- [Salesforce](integrations.md): Provides event monitoring logs for detailed performance and security data. Status: planned. Subcategory: CRM.
- [ServiceNow](integrations.md): Provides system and audit logs for platform activity. Status: planned. Subcategory: ITSM.
- [Slack](integrations.md): Provides audit logs for workspace access, settings changes, and user activity. Status: planned. Subcategory: Collaboration.
- [Zoom](integrations.md): Provides logs for meetings, webinars, user activity, and security events. Status: planned. Subcategory: Collaboration.

## Cloud Native

- [Amazon EKS](integrations.md): Managed Kubernetes service; integrates with CloudTrail and CloudWatch. Status: planned. Subcategory: Kubernetes.
- [Aqua Security](integrations.md): Provides security for containers, Kubernetes, and serverless applications. Status: planned. Subcategory: CNAPP.
- [Azure Kubernetes Service (AKS)](integrations.md): Managed Kubernetes service; provides control plane and node logs. Status: planned. Subcategory: Kubernetes.
- [Google Kubernetes Engine (GKE)](integrations.md): Managed Kubernetes service; provides audit and workload logs. Status: planned. Subcategory: Kubernetes.
- [Kubernetes](integrations.md): Provides a chronological record of calls to the Kubernetes API server. Status: planned. Subcategory: Kubernetes.
- [Lacework](integrations.md): Provides alerts and data on cloud workloads, containers, and accounts. Status: planned. Subcategory: CNAPP.
- [Orca Security](integrations.md): Provides agentless security and compliance findings for cloud estates. Status: planned. Subcategory: CNAPP.
- [Palo Alto Networks Prisma Cloud](integrations.md): Provides alerts and audit logs for cloud security posture and workload protection. Status: planned. Subcategory: CNAPP.
- [Red Hat OpenShift](integrations.md): Enterprise Kubernetes platform; generates audit and container logs. Status: planned. Subcategory: Kubernetes.
- [Sysdig Secure](integrations.md): Provides runtime threat detection, vulnerability scanning, and compliance data. Status: planned. Subcategory: CNAPP.
- [Wiz](integrations.md): Provides cloud security findings, including vulnerabilities, misconfigs, and threats. Status: planned. Subcategory: CNAPP.

## Cloud Platform

- [Amazon](integrations/amazon.md): Stream events through MSK, store and replay them in S3, ship them to CloudWatch or Amazon Security Lake in OCSF, and pull messages from SQS, all with first-class IAM integration. Status: available. Subcategory: Platform.
- [Amazon CloudWatch Logs](integrations/amazon/cloudwatch.md): Centralized logging for AWS resources, applications, and custom logs. Status: available. Subcategory: Log Management.
- [Amazon GuardDuty](integrations.md): Provides managed threat detection findings for AWS accounts and workloads. Status: planned. Subcategory: Threat Detection.
- [Amazon Route 53 Logs](integrations.md): Logs DNS queries received by Amazon Route 53 for security analysis. Status: planned. Subcategory: DNS Logs.
- [Amazon S3 Access Logs](integrations.md): Logs requests made to Amazon S3 buckets for access auditing and security analysis. Status: planned. Subcategory: Storage Logs.
- [Amazon VPC Flow Logs](integrations.md): Captures IP traffic information for Amazon VPC network monitoring and threat detection. Status: planned. Subcategory: Flow Logs.
- [AWS CloudTrail](integrations.md): Logs all API activity in an AWS account for security and compliance. Status: planned. Subcategory: Audit Logs.
- [AWS Security Hub](integrations.md): Aggregates security findings from various AWS services and third-party tools. Status: planned. Subcategory: Security Posture.
- [AWS WAF Logs](integrations.md): Provides detailed logs of web requests inspected by AWS WAF. Status: planned. Subcategory: WAF Logs.
- [Azure Activity Logs](integrations.md): Records subscription-level events in Azure, tracking control-plane operations. Status: planned. Subcategory: Audit Logs.
- [Azure Firewall Logs](integrations.md): Captures network and application traffic rules, and threat intelligence logs. Status: planned. Subcategory: Firewall Logs.
- [Azure Log Analytics](integrations/microsoft/azure-log-analytics.md): Query workspace data and send events to Azure Monitor Logs with Tenzir. Status: available. Subcategory: Log Management.
- [Azure NSG Flow Logs](integrations.md): Captures information about IP traffic flowing through a Network Security Group (NSG) for network visibility and security analysis. Status: planned. Subcategory: Flow Logs.
- [Azure Storage Logs](integrations.md): Logs authenticated requests against Azure Storage services. Status: planned. Subcategory: Storage Logs.
- [GCP Firewall Logs](integrations.md): Logs traffic allowed or denied by GCP firewall rules, essential for network security monitoring and troubleshooting. Status: planned. Subcategory: Firewall Logs.
- [Google](integrations/google.md): Connect Google Cloud, Google SecOps, and Google Workspace: stream through Pub/Sub, store in Cloud Storage, read Cloud Logging, write Cloud Monitoring metrics, and ship UDM events to SecOps. Status: available. Subcategory: Platform.
- [Google Cloud Audit Logs](integrations.md): Records admin activity, data access, and system events in GCP. Status: planned. Subcategory: Audit Logs.
- [Google Cloud DNS Logs](integrations.md): Logs DNS queries processed by Cloud DNS for security analysis. Status: planned. Subcategory: DNS Logs.
- [Google Cloud Logging](integrations/google/cloud-logging.md): Send events to Google's log management solution Status: available. Subcategory: Log Management.
- [Google Cloud VPC Flow Logs](integrations.md): Captures network flow samples from VM instances for monitoring. Status: planned. Subcategory: Flow Logs.
- [Google Security Command Center](integrations.md): Centralized vulnerability and threat reporting for Google Cloud. Status: planned. Subcategory: Security Posture.
- [Microsoft](integrations/microsoft.md): Connect Azure, Microsoft 365, and Windows: stream through Event Hubs, store in Blob Storage, ingest into Sentinel, and parse the full Windows telemetry surface. Status: available. Subcategory: Platform.
- [Microsoft Defender for Cloud](integrations.md): Provides security alerts and recommendations for cloud workloads. Status: planned. Subcategory: Security Posture.
- [Microsoft Entra ID Logs](integrations.md): Includes sign-in, audit, and provisioning logs for identity security monitoring. Status: planned. Subcategory: Identity Logs.
- [Microsoft Graph](integrations/microsoft/graph.md): Microsoft Graph is the unified API for Microsoft 365, Microsoft Entra ID, and other Microsoft cloud services. Status: available. Subcategory: Platform.
- [Oracle Cloud Infrastructure (OCI) Audit](integrations.md): Logs API calls made to public OCI endpoints. Status: planned. Subcategory: Audit Logs.

## Data Movement

- [Amazon Kinesis](integrations/amazon/kinesis.md): Ingest and process real-time data streams from Amazon Kinesis. Status: available. Subcategory: Message Broker.
- [Amazon MSK](integrations/amazon/msk.md): Publish and subscribe to Amazon's managed Kafka service. Status: available. Subcategory: Message Broker.
- [Amazon SQS](integrations/amazon/sqs.md): Send, receive, and manage messages between distributed applications. Status: available. Subcategory: Message Broker.
- [AMQP](integrations/amqp.md): Send and receive messages between systems using a standardized, protocol-based approach. Status: available. Subcategory: Message Broker.
- [Apache Avro](integrations/avro.md): Decode schema-driven Apache Avro binary data from streams, files, and message brokers. Status: available. Subcategory: Data Serialization.
- [Azure Event Hubs](integrations/microsoft/azure-event-hubs.md): Real-time data streaming platform and event ingestion service. Status: available. Subcategory: Message Broker.
- [Email](integrations.md): Send pipeline contents as email via SMTP. Status: available. Subcategory: Email.
- [File](integrations/file.md): Read from and write to files. Status: available. Subcategory: File System.
- [Fluent Bit](integrations/fluent-bit.md): Collect, process, and forward logs and metrics from various sources to many sinks. Status: available. Subcategory: Log Shipper.
- [FTP](integrations/ftp.md): Transfer files between a client and a server using a reliable, connection-based protocol. Status: available. Subcategory: Network Protocol.
- [Google Cloud Pub/Sub](integrations/google/cloud-pubsub.md): Send, receive, and process messages between decoupled applications and services. Status: available. Subcategory: Message Broker.
- [HTTP](integrations/http.md): Transfer and receive data between clients and servers using a request-response protocol. Status: available. Subcategory: Network Protocol.
- [Kafka](integrations/kafka.md): Publish, subscribe, store, and process streams of records in a distributed messaging system. Status: available. Subcategory: Message Broker.
- [NATS](integrations/nats.md): NATS is a messaging system for services, edge deployments, and cloud-native applications. Tenzir integrates with NATS JetStream to consume messages from subjects and publish events back to subjects. Status: available. Subcategory: Message Broker.
- [Network Interface Card](integrations/nic.md): Acquire packets from the network and process them with pipelines. Status: available. Subcategory: Packet Capture.
- [NXLog](integrations/nxlog.md): Ships Windows Event Logs and other telemetry from the NXLog Agent to Tenzir. Status: available. Subcategory: Log Shipper.
- [OpenWEC](integrations/openwec.md): Receives the Windows events that the open-source Windows Event Collector for Linux gathers. Status: available. Subcategory: Log Shipper.
- [RabbitMQ](integrations.md): Provides logs for connections, channels, and server events. Status: planned. Subcategory: Message Broker.
- [RELP](integrations/relp.md): Receive Syslog messages with application-level acknowledgements, retransmission, and optional TLS. Status: available. Subcategory: Network Protocol.
- [rsyslog](integrations/rsyslog.md): Forward Syslog to Tenzir with RELP acknowledgements, retries, queues, and optional mutual TLS. Status: available. Subcategory: Log Shipper.
- [Syslog](integrations/syslog.md): Send and receive Syslog over UDP, TCP, and RELP. Status: available. Subcategory: Syslog.
- [TCP](integrations/tcp.md): Establish, maintain, and terminate reliable, connection-oriented communication over IP networks. Status: available. Subcategory: Network Protocol.
- [UDP](integrations/udp.md): Send and receive lightweight, connectionless datagrams over IP networks. Status: available. Subcategory: Network Protocol.
- [Winlogbeat](integrations/winlogbeat.md): Ships Windows Event Logs from Elastic's Winlogbeat agent to Tenzir. Status: available. Subcategory: Log Shipper.
- [ZeroMQ](integrations/zeromq.md): Send, receive, and route messages asynchronously over various transport protocols. Status: available. Subcategory: Message Broker.

## Data Stores

- [Amazon S3](integrations/amazon/s3.md): Store, retrieve, and manage data objects in a scalable and durable cloud storage service. Status: available. Subcategory: Object Storage.
- [Apache Iceberg](integrations/iceberg.md): An open table format for building lakehouses on object storage, with atomic commits, hidden partitioning, and schema evolution. Status: available. Subcategory: Lakehouse.
- [AWS Glue](integrations/amazon/glue.md): Write Iceberg tables to the AWS Glue Data Catalog and query them with Athena. Status: available. Subcategory: Lakehouse.
- [Azure Blob Storage](integrations/microsoft/azure-blob-storage.md): Store, retrieve, and manage unstructured data at scale. Status: available. Subcategory: Object Storage.
- [Azure Data Lake Storage (ADLS)](integrations.md): Microsoft's scalable and secure data lake solution, the primary destination for security data archival and analytics within the Azure ecosystem. Status: planned. Subcategory: Object Storage.
- [ClickHouse](integrations/clickhouse.md): Send structured events to ClickHouse tables. Status: available. Subcategory: Analytical Database.
- [Cloud Lakehouse](integrations/google/cloud-lakehouse.md): Read and write Iceberg tables in Google's Lakehouse for Apache Iceberg (formerly BigLake) and query them with BigQuery. Status: available. Subcategory: Lakehouse.
- [Databricks](integrations.md): A unified platform for data and AI, enabling advanced analytics and machine learning on security data stored in an open "lakehouse" format. Status: planned. Subcategory: Lakehouse.
- [DuckDB](integrations/duckdb.md): Read from and write to DuckDB database files with an embedded DuckDB engine. Status: available. Subcategory: Analytical Database.
- [Elasticsearch](integrations/elasticsearch.md): Index, search, and analyze data in a distributed and scalable manner. Status: available. Subcategory: Search & Analytics.
- [Google Cloud Storage](integrations/google/cloud-storage.md): Store, retrieve, and manage data objects across a scalable, cloud-based environment. Status: available. Subcategory: Object Storage.
- [Hydrolix](integrations/hydrolix.md): Stream security telemetry into Hydrolix tables and query it back. Status: available. Subcategory: Analytical Database.
- [Microsoft SQL Server](integrations/microsoft/sql-server.md): Provides audit logs for database activity, logins, and errors. Status: available. Subcategory: Relational Database.
- [MongoDB](integrations.md): Provides audit logs for database events, including DDL, DML, and auth. Status: planned. Subcategory: Document Database.
- [MySQL](integrations/mysql.md): Connects to MySQL over the network using the MySQL wire protocol. Status: available. Subcategory: Relational Database.
- [OpenSearch](integrations/opensearch.md): Search, analyze, and visualize data with a distributed, open-source platform. Status: available. Subcategory: Search & Analytics.
- [Oracle Database](integrations.md): Provides unified audit trail for database activities. Status: planned. Subcategory: Relational Database.
- [PostgreSQL](integrations.md): Provides detailed logs of database queries, errors, and connections. Status: planned. Subcategory: Relational Database.
- [Redis](integrations/redis.md): Redis is an in-memory data store that applications use as a cache, message broker, and work queue. Tenzir pops items from Redis lists, subscribes to channels, and writes events to lists, channels, and keys. Status: available. Subcategory: In-Memory Store.
- [Snowflake](integrations/snowflake.md): Store, analyze, and share structured and semi-structured data with a cloud-based warehouse. Status: available. Subcategory: Data Warehouse.

## DevOps

- [GitHub](integrations.md): Provides audit logs for repository, user, and organization activity. Status: planned. Subcategory: Source Control.
- [GitHub Actions](integrations.md): Integrated CI/CD; provides workflow and step logs. Status: planned. Subcategory: CI/CD.
- [GitLab](integrations.md): Provides audit events for project, group, and instance-level activity. Status: planned. Subcategory: Source Control.
- [Terraform](integrations.md): Provides audit logs for infrastructure changes made via Terraform Cloud/Enterprise. Status: planned. Subcategory: Infrastructure as Code.

## Email Security

- [Barracuda Email Security Gateway](integrations.md): Logs email traffic, spam filtering, and threat detection events. Status: planned. Subcategory: Secure Email Gateway.
- [Cisco Secure Email](integrations.md): Provides logs for email threat defense, encryption, and data loss prevention. Status: planned. Subcategory: Secure Email Gateway.
- [Mimecast](integrations.md): Provides email gateway logs, including spam, malware, and policy actions. Status: planned. Subcategory: Secure Email Gateway.
- [Proofpoint](integrations.md): Provides detailed logs on email traffic, threat detection, and filtering. Status: planned. Subcategory: Secure Email Gateway.

## Endpoint Security

- [Cisco Secure Endpoint (AMP)](integrations.md): Prevents breaches and provides visibility into endpoint threats. Status: planned. Subcategory: EDR.
- [CrowdStrike](integrations/crowdstrike.md): Provides real-time event data including process, file, and network activity. Status: available. Subcategory: EDR.
- [Cybereason Defense Platform](integrations.md): Operation-centric EDR that provides context around malicious operations. Status: planned. Subcategory: EDR.
- [ESET PROTECT](integrations.md): Multi-layered endpoint protection with cloud-based management. Status: planned. Subcategory: Endpoint Protection.
- [Microsoft Defender](integrations/microsoft/defender.md): Detect, prevent, and respond to security threats across endpoints and networks. Status: available. Subcategory: XDR.
- [Palo Alto Networks Cortex XDR](integrations.md): Collects and correlates data from endpoint, network, and cloud sources. Status: planned. Subcategory: XDR.
- [SentinelOne Singularity Platform](integrations.md): Delivers autonomous endpoint protection with real-time threat data. Status: planned. Subcategory: EDR.
- [Sophos Intercept X](integrations.md): Advanced endpoint protection with anti-ransomware and EDR capabilities. Status: planned. Subcategory: EDR.
- [Symantec Endpoint Security](integrations.md): Traditional endpoint protection with threat prevention capabilities. Status: planned. Subcategory: Endpoint Protection.
- [Tanium](integrations.md): Provides real-time endpoint visibility, management, and security data. Status: planned. Subcategory: Endpoint Management.
- [Trellix Endpoint Security (HX)](integrations.md): Combines McAfee and FireEye technologies for endpoint protection. Status: planned. Subcategory: EDR.
- [Velociraptor](integrations/velociraptor.md): Collect, monitor, and analyze endpoint data for digital forensics and incident response. Status: available. Subcategory: DFIR.
- [VMware Carbon Black Cloud](integrations.md): Provides endpoint visibility and threat detection data. Status: planned. Subcategory: EDR.

## Identity & Access

- [Auth0](integrations.md): Provides detailed authentication and authorization event logs for applications. Status: planned. Subcategory: Customer IAM.
- [Cisco Duo](integrations.md): Provides authentication, administrator, and telephony logs for MFA events. Status: planned. Subcategory: MFA.
- [CyberArk](integrations.md): Manages and monitors privileged account activity. Status: planned. Subcategory: PAM.
- [JumpCloud](integrations.md): Provides directory, SSO, and device management event logs. Status: planned. Subcategory: Directory Platform.
- [Microsoft Entra ID](integrations.md): Crucial identity logs including sign-ins, audits, and provisioning. Status: planned. Subcategory: Identity Provider.
- [Okta](integrations.md): Provides system logs detailing all user and admin activity in the tenant. Status: planned. Subcategory: Identity Provider.
- [OneLogin](integrations.md): Provides event logs for user authentications, app access, and admin changes. Status: planned. Subcategory: Identity Provider.
- [PingFederate / PingOne](integrations.md): Provides logs for federation, authentication, and SSO events. Status: planned. Subcategory: Identity Provider.

## Infrastructure

- [Apache HTTP Server](integrations.md): Provides common log format access logs and detailed error logs. Status: planned. Subcategory: Web Server.
- [BIND (ISC)](integrations.md): Standard DNS server, provides query logs for monitoring. Status: planned. Subcategory: DNS Server.
- [HashiCorp Vault](integrations.md): Provides detailed audit logs of all requests and responses to Vault. Status: planned. Subcategory: Secrets Management.
- [Microsoft DNS Server](integrations.md): Provides DNS query and audit logs for monitoring name resolution and detecting malicious activity on Windows networks. Status: planned. Subcategory: DNS Server.
- [Microsoft IIS](integrations.md): Provides logs for web requests, including client IP, URL, and status. Status: planned. Subcategory: Web Server.
- [Nginx](integrations.md): Provides detailed access logs of HTTP requests and error logs. Status: planned. Subcategory: Web Server.
- [VMware vSphere / ESXi](integrations.md): Provides logs from vCenter Server and ESXi hosts for monitoring and audit. Status: planned. Subcategory: Virtualization.

## Network Security

- [Akamai Secure Internet Access](integrations.md): Provides logs for DNS, proxy, and threat intelligence. Status: planned. Subcategory: Secure Web Gateway.
- [Barracuda WAF](integrations.md): Logs web traffic, attacks, and access control events. Status: planned. Subcategory: WAF.
- [Check Point Next Generation Firewall](integrations.md): Provides comprehensive security logs from firewall and threat blades. Status: planned. Subcategory: NGFW.
- [Cisco](integrations/cisco.md): Connect the Cisco security portfolio: firewall and IPS events from ASA and Firepower, DNS-layer telemetry from Umbrella, plus Duo, Secure Email, and Secure Endpoint. Status: available. Subcategory: Platform.
- [Cisco ASA / Firepower](integrations.md): Generates firewall, intrusion, and connection event logs. Status: planned. Subcategory: NGFW.
- [Cisco Umbrella](integrations.md): Provides DNS query logs for security visibility and threat detection. Status: planned. Subcategory: DNS Security.
- [Cloudflare Gateway / Access](integrations.md): Logs DNS queries, HTTP requests, and access events for Zero Trust security. Status: planned. Subcategory: Zero Trust Access.
- [Corelight](integrations.md): Enterprise appliance for Zeek, providing rich network telemetry. Status: planned. Subcategory: NDR.
- [D4 Project](integrations/d4.md): D4 is an open-source sensor network for distributed network monitoring by CIRCL. Tenzir acts as a D4 analyzer that consumes pcap files and passive DNS records from the analyzer queues of a D4 server. Status: available. Subcategory: Network Monitoring.
- [Darktrace](integrations.md): Uses AI to detect anomalous behavior on the network. Status: planned. Subcategory: NDR.
- [ExtraHop Reveal(x)](integrations.md): Provides real-time network analysis and threat detection. Status: planned. Subcategory: NDR.
- [F5 BIG-IP (LTM/ASM)](integrations.md): Generates logs for local traffic management and application security events. Status: planned. Subcategory: WAF.
- [Fortinet FortiGate](integrations.md): Provides logs for firewall traffic, web filter, IPS, and application control. Status: planned. Subcategory: NGFW.
- [Imperva Cloud WAF](integrations.md): Provides detailed web application attack and access logs. Status: planned. Subcategory: WAF.
- [Infoblox](integrations.md): Provides DNS, DHCP, and IPAM logs for network visibility and security. Status: planned. Subcategory: DDI.
- [NetFlow](integrations/netflow.md): Collect and process NetFlow v5, NetFlow v9, and IPFIX flow telemetry. Status: available. Subcategory: Network Monitoring.
- [Netskope Next Gen SWG](integrations.md): Provides detailed logs on cloud app usage, web traffic, and threats. Status: planned. Subcategory: Secure Web Gateway.
- [Palo Alto Networks NGFW / Panorama](integrations.md): Generates traffic, threat, URL, and system logs from firewalls. Status: planned. Subcategory: NGFW.
- [Snort](integrations.md): Generates alerts for detected network intrusions. Status: planned. Subcategory: IDS/IPS.
- [Suricata](integrations/suricata.md): Detect, log, and analyze network traffic for intrusion detection, prevention, and monitoring. Status: available. Subcategory: IDS/IPS.
- [Vectra AI](integrations.md): Provides AI-driven threat detection and response for network traffic. Status: planned. Subcategory: NDR.
- [Zeek](integrations/zeek.md): Inspect, log, and analyze network traffic for security and operational insights. Status: available. Subcategory: Network Monitoring.
- [Zscaler](integrations/zscaler.md): Logs all web, firewall, and DNS traffic for users and locations. Status: available. Subcategory: Secure Web Gateway.

## Observability

- [Axiom](integrations/axiom.md): Ingest events into Axiom datasets and query them with APL transpilation. Status: available. Subcategory: Log Management.
- [Datadog](integrations.md): A leading observability platform that increasingly ingests security logs to provide unified visibility across security and operations. Status: planned. Subcategory: Monitoring Platform.
- [Google Cloud Monitoring](integrations/google/cloud-monitoring.md): Send metric events, such as gauges, counters, and histograms, to Google Cloud Monitoring as user-defined metrics. Status: available. Subcategory: Metrics.
- [Grafana Loki](integrations/grafana-loki.md): Query and stream live Grafana Loki clusters, read Loki 4 object-storage archives directly, and push logs via Loki's HTTP Push API. Status: available. Subcategory: Log Management.
- [Graylog](integrations/graylog.md): Collect, index, and analyze log data for monitoring and troubleshooting. Status: available. Subcategory: Log Management.
- [New Relic](integrations.md): An observability platform that correlates performance metrics with security data to provide context during incident investigations. Status: planned. Subcategory: Monitoring Platform.
- [OpenTelemetry](integrations/opentelemetry.md): Receive OpenTelemetry logs, metrics, and traces over OTLP/HTTP or OTLP/gRPC. Status: available. Subcategory: Telemetry.
- [Prometheus](integrations/prometheus.md): Send metric events to Prometheus-compatible Remote Write receivers, including Prometheus, Grafana Mimir, Cortex, Thanos Receive, and VictoriaMetrics. Status: available. Subcategory: Metrics.
- [Sumo Logic](integrations.md): A cloud-native platform for both security and operational intelligence, serving as a key analytics destination for many organizations. Status: planned. Subcategory: Log Management.
- [VictoriaLogs](integrations/victorialogs.md): Store logs in a fast, resource-efficient database and search them with LogsQL. Status: available. Subcategory: Log Management.

## Operating System

- [Kunai](integrations/kunai.md): Monitors Linux hosts with eBPF and records process, file, and network activity. Status: available. Subcategory: Linux Telemetry.
- [Linux Auditd](integrations.md): Provides detailed audit records of system calls and file access. Status: planned. Subcategory: Audit Logging.
- [Microsoft Windows Event Collector](integrations/microsoft/windows-event-collector.md): Receives events from a Windows Event Collector through the shipping agent of your choice. Status: available. Subcategory: Windows Telemetry.
- [Microsoft Windows Event Forwarding](integrations/microsoft/windows-event-forwarding.md): Acts as the collector for Windows Event Forwarding, without a Windows server or shipping agent. Status: available. Subcategory: Windows Telemetry.
- [Microsoft Windows Event Logs](integrations/microsoft/windows-event-logs.md): Collects Security, System, Application, and other critical OS logs. Status: available. Subcategory: Windows Telemetry.
- [Microsoft Windows EVTX Files](integrations/microsoft/evtx.md): Parses exported Windows Event Log files in the binary EVTX format for forensic analysis. Status: available. Subcategory: Windows Telemetry.
- [osquery](integrations.md): Uses SQL to query low-level operating system information and activity. Status: planned. Subcategory: Host Instrumentation.
- [PowerShell Script Block Logging](integrations/powershell-script-block-logging.md): Captures deobfuscated PowerShell commands, critical for detecting fileless malware and living-off-the-land attacks. Status: available. Subcategory: Windows Telemetry.
- [Sysmon](integrations/sysmon.md): Advanced system monitor that logs detailed host activity for threat hunting. Status: available. Subcategory: Windows Telemetry.

## Security

- [alphaMountain](integrations/alphamountain.md): Enrich DNS, web, and network telemetry with real-time threat intelligence. Status: available. Subcategory: Threat Intelligence.
- [isMalicious](integrations/ismalicious.md): Load STIX threat intelligence over TAXII into a local lookup table and enrich OCSF events in the stream. Status: available. Subcategory: Threat Intelligence.

## Security Analytics

- [Amazon Security Lake](integrations/amazon/security-lake.md): Send OCSF events to Amazon Security Lake. Status: available. Subcategory: Security Data Lake.
- [ArcSight](integrations/arcsight.md): OpenText ArcSight is a SIEM and log management ecosystem. Tenzir integrates with ArcSight through open interfaces such as CEF, Syslog, Kafka, and the ArcSight Logger REST API. Status: available. Subcategory: SIEM.
- [Google SecOps](integrations/google/secops.md): Send events to Google SecOps Status: available. Subcategory: SIEM.
- [IBM QRadar](integrations/qradar.md): Send security events to IBM Security QRadar for SIEM analytics and incident investigation. Status: available. Subcategory: SIEM.
- [Microsoft Sentinel](integrations/microsoft/sentinel.md): Prepare and route security telemetry for Microsoft's cloud-native SIEM. Status: available. Subcategory: SIEM.
- [nano](integrations/nano.md): Run a self-hosted SIEM that stores OCSF natively for search, detections, cases, and AI-assisted triage. Status: available. Subcategory: SIEM.
- [Palo Alto Networks Cortex XSIAM](integrations.md): A security operations platform that integrates SIEM, XDR, and SOAR, representing a strategic destination for Palo Alto Networks customers. Status: planned. Subcategory: SIEM.
- [SentinelOne Data Lake](integrations/sentinelone-data-lake.md): Send events to SentinelOne Singularity™ Data Lake Status: available. Subcategory: Security Data Lake.
- [Sigma](integrations/sigma.md): Run stock Sigma detection rules on streaming events, natively on OCSF. Status: available. Subcategory: Detection Content.
- [Splunk](integrations/splunk.md): Collect, index, and analyze machine-generated data for monitoring, searching, and troubleshooting. Status: available. Subcategory: SIEM.
- [Wazuh](integrations/wazuh.md): Collects security telemetry and runs detections. Status: available. Subcategory: SIEM.
- [YARA](integrations/yara.md): Scan files and byte streams with YARA-X rules directly in the pipeline. Status: available. Subcategory: Detection Content.

## Vulnerability Management

- [Qualys VMDR](integrations.md): Provides vulnerability detection, asset inventory, and threat intelligence data. Status: planned. Subcategory: Vulnerability Scanner.
- [Rapid7 InsightVM / Nexpose](integrations.md): Provides vulnerability scan data, asset risk scores, and remediation tracking. Status: planned. Subcategory: Vulnerability Scanner.
- [Tenable.io / Nessus](integrations.md): Provides vulnerability scan results, asset data, and findings. Status: planned. Subcategory: Vulnerability Scanner.
