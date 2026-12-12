"""OpenTelemetry tracing, off unless configured.

- APPLICATIONINSIGHTS_CONNECTION_STRING set: traces (HTTP requests and SQL statements) and the "app"
  loggers go to Azure Monitor / Application Insights through the azure-monitor-opentelemetry distro.
- OTEL_CONSOLE_EXPORTER=true: the same spans are printed to stdout, for local debugging.
- Otherwise nothing is set up and the app runs without telemetry.
"""

from __future__ import annotations

import logging
from typing import Literal

from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.trace import TracerProvider
from sqlalchemy import Engine

from app import __version__
from app.core.config import Settings

logger = logging.getLogger("app.telemetry")

TelemetryMode = Literal["azure-monitor", "console", "disabled"]


def instrument(app: FastAPI, engine: Engine, tracer_provider: TracerProvider | None = None) -> None:
    """Trace incoming requests (except health probes) and outgoing SQL."""
    FastAPIInstrumentor.instrument_app(app, excluded_urls="health", tracer_provider=tracer_provider)
    SQLAlchemyInstrumentor().instrument(engine=engine, tracer_provider=tracer_provider)


def configure_telemetry(app: FastAPI, engine: Engine, settings: Settings) -> TelemetryMode:
    resource = Resource.create(
        {"service.name": settings.otel_service_name, "service.version": __version__}
    )

    if settings.applicationinsights_connection_string:
        from azure.monitor.opentelemetry import configure_azure_monitor

        configure_azure_monitor(
            connection_string=settings.applicationinsights_connection_string.get_secret_value(),
            resource=resource,
            logger_name="app",
            # This app is instrumented explicitly below; skip the distro's own FastAPI patching.
            instrumentation_options={"fastapi": {"enabled": False}},
        )
        instrument(app, engine)
        logger.info("telemetry: exporting to Azure Monitor")
        return "azure-monitor"

    if settings.otel_console_exporter:
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider as SdkTracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

        provider = SdkTracerProvider(resource=resource)
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        trace.set_tracer_provider(provider)
        instrument(app, engine, provider)
        logger.info("telemetry: printing spans to stdout")
        return "console"

    return "disabled"
