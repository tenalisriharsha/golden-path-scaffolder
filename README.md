# golden-path-scaffolder

[![CI](https://github.com/tenalisriharsha/golden-path-scaffolder/actions/workflows/ci.yml/badge.svg)](https://github.com/tenalisriharsha/golden-path-scaffolder/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

One command scaffolds a production-ready service on the **golden path** —
the same kind of internal tool platform teams build so that every new
service starts with the right defaults instead of a blank directory.

```bash
goldpath new orders-api --flavor fastapi
```

## Preview

A real generated service (`orders-api`), installed, running, and taking
live traffic — the interactive API docs it ships with, out of the box:

![Generated service's Swagger UI: /healthz and /metrics](docs/screenshots/03-generated-service-docs.png)

<details>
<summary>More views</summary>

The terminal images below are produced by
[`docs/screenshots/capture.py`](docs/screenshots/capture.py), which runs
each displayed command and renders its real output and exit code.

![goldpath new, scaffolding 13 files](docs/screenshots/01-new.png)

![goldpath list: available flavors](docs/screenshots/02-list.png)

![Real traffic on the generated service's own /metrics endpoint](docs/screenshots/04-metrics.png)

![The Grafana dashboard JSON generated alongside the service](docs/screenshots/05-grafana.png)

The Go flavor is a genuinely different template, not a port of the FastAPI
one — a second real generated service (`inventory-svc`), built and run:

![goldpath new --flavor go, scaffolding 11 files](docs/screenshots/06-new-go.png)

![go build && go test on the generated service, both green](docs/screenshots/07-go-build-test.png)

![Real traffic on the Go service's own /metrics, via promhttp](docs/screenshots/08-go-metrics.png)

</details>

## What a generated service gets

| Asset | Status |
| --- | --- |
| Service skeleton with `/healthz` endpoint (Go or FastAPI) | ✅ Phase 1 |
| Template engine (`{{ var }}`, `{% if %}`), zero dependencies | ✅ Phase 1 |
| Dockerfile + GitHub Actions CI (FastAPI) | ✅ Phase 2 |
| Test setup inside the generated service (FastAPI) | ✅ Phase 2 |
| Prometheus metrics endpoint (FastAPI) | ✅ Phase 2 |
| Dockerfile + GitHub Actions CI (Go) | ✅ Phase 3 |
| Test setup + Prometheus metrics (Go) | ✅ Phase 3 |
| Kubernetes manifests + Grafana dashboard JSON | ✅ Phase 4 |
| Golden path philosophy docs | ✅ Phase 5 |

## Usage

```bash
# Requires Python 3.10 or newer
pip install -e .
goldpath list                          # show available flavors
goldpath new orders-api --flavor fastapi --output ./services
goldpath new inventory-svc --flavor go --output ./services --no-k8s  # skip platform assets
```

A generated FastAPI service now includes the full production set:

```
orders-api/
├── Dockerfile               # multi-stage build, non-root user
├── .dockerignore
├── .github/workflows/ci.yml # lint, test, build on push/PR
├── README.md
├── requirements.txt         # fastapi, uvicorn, prometheus-client
├── requirements-dev.txt     # pytest, httpx, ruff
├── conftest.py
├── app/
│   ├── __init__.py
│   └── main.py              # /healthz + /metrics (Prometheus) endpoints
├── tests/
│   └── test_health.py
├── k8s/
│   ├── deployment.yaml       # probes wired to /healthz, resource limits
│   └── service.yaml
└── grafana/
    └── dashboard.json        # request rate + total requests panels
```

Every request the generated service handles is counted in a
`<service>_requests_total` Prometheus counter, exposed on `GET /metrics`.

A generated Go service now includes the equivalent production set:

```
orders-api/
├── Dockerfile               # multi-stage build, distroless runtime image
├── .dockerignore
├── .github/workflows/ci.yml # vet, test, build, docker build on push/PR
├── README.md
├── go.mod                   # module + github.com/prometheus/client_golang
├── go.sum
├── cmd/server/
│   ├── main.go               # /healthz + /metrics (promhttp) endpoints
│   └── main_test.go
├── k8s/
│   ├── deployment.yaml       # probes wired to /healthz, resource limits
│   └── service.yaml
└── grafana/
    └── dashboard.json        # request rate + total requests panels
```

The Go and FastAPI production sets expose the same request-counter metric
convention: `<service>_requests_total`, labeled by path, method, and status
code — which is exactly what `grafana/dashboard.json` graphs.

The Kubernetes manifests and Grafana dashboard are included by default; pass
`--no-k8s` to skip them (for teams targeting a different platform). This is
the first place the template engine's `{% if %}` conditional does real work:
the generated `README.md`'s "Deploy to Kubernetes" and "Observability"
sections are only rendered when `--no-k8s` is not set.

## Development

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pytest
pytest
```

The scaffolder itself has **zero runtime dependencies** — the template
engine is built in-house. Dependencies like `fastapi` or `uvicorn` belong
to the *generated* services, not to this tool.

## Layout

- `src/goldpath/engine.py` — template engine
- `src/goldpath/flavors.py` — flavor registry (`go`, `fastapi`)
- `src/goldpath/scaffold.py` — generation pipeline
- `src/goldpath/cli.py` — `goldpath` CLI
- `src/goldpath/templates/` — one template tree per flavor
- `tests/` — pytest suite
- `docs/golden-path.md` — why each generated asset exists

## Status

Complete at version 0.1. The phase-by-phase build history is in [PROGRESS.md](PROGRESS.md) and known limitations and ideas for next steps are in [DAILY_REPORT.md](DAILY_REPORT.md). [docs/golden-path.md](docs/golden-path.md) explains why each generated asset exists.

## License

[MIT](LICENSE)
