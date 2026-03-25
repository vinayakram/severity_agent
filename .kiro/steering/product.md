# Product

AI Ops Agents - Severity Agent is a config-driven, infrastructure-independent severity classification system for operational monitoring.

It evaluates a normalized snapshot of system metrics against a YAML rule set and produces a structured severity result (SEV1/SEV2/SEV3) with a list of triggered incidents. An optional LLM adapter can generate a human-readable summary, but the LLM is never used to determine severity — classification is always deterministic.

The intended integration point is upstream: a metrics adapter normalizes telemetry from any source (Azure Monitor, CloudWatch, Datadog, Prometheus, etc.) into the internal `MetricSnapshot` schema before passing it to the agent.

Ticket creation (e.g., GitHub Issues) is supported via a pluggable adapter, gated by a configurable policy (default: SEV1 only).
