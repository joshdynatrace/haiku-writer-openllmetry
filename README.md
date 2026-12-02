# Haiku writer — OpenLLMetry (before migration)

Example app for the OpenLLMetry → OpenInference migration video.
It calls Claude through AWS Bedrock and is instrumented with Traceloop OpenLLMetry,
following the [Dynatrace OpenLLMetry docs](https://docs.dynatrace.com/docs/observe/dynatrace-for-ai-observability/get-started/openllmetry):
`Traceloop.init()` exports traces and metrics straight to the Dynatrace OTLP endpoint.

## Run

```sh
cp .env.sample .env   # fill in DT_ENDPOINT, DT_API_TOKEN, AWS credentials
make install
make run              # terminal 1
make request          # terminal 2: one haiku
make load             # terminal 2: 10 haikus, so there's baseline data
```

`DT_API_TOKEN` is a classic access token (the app sends it as `Api-Token`) with the
`openTelemetryTrace.ingest`, `metrics.ingest`, and `logs.ingest` scopes.

## Migrate

Open this folder in a coding agent with the Dynatrace skills installed and ask:

```text
Migrate this app off OpenLLMetry onto OpenInference.
```

The skill commits the migration to a new branch. To get back to the "before" state, switch back to `main` with `git checkout main`, then delete the migration branch.
