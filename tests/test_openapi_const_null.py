"""OpenAPI 3.1 null constants are exact values for requests (#1000)."""

from __future__ import annotations

import pytest

from pywrkr.openapi_import import OpenApiImportConfig, openapi_to_scenario

NULLABLE = {"type": ["string", "null"]}


def _import_body(schema):
    spec = {
        "openapi": "3.1.0",
        "info": {"title": "Widgets", "version": "1"},
        "paths": {
            "/widgets": {
                "post": {
                    "requestBody": {"content": {"application/json": {"schema": schema}}},
                    "responses": {"200": {"description": "OK"}},
                }
            }
        },
    }
    return openapi_to_scenario(spec, OpenApiImportConfig(methods=("POST",)))


@pytest.mark.parametrize("required", [True, False])
def test_const_null_fills_body_property_with_none(required):
    report = _import_body(
        {
            "type": "object",
            "required": ["tag"] if required else [],
            "properties": {"tag": {**NULLABLE, "const": None}},
        }
    )
    (step,) = report.scenario["steps"]
    assert step["body"] == {"tag": None}
    assert report.placeholders == []


def test_const_null_fills_the_whole_body():
    report = _import_body({**NULLABLE, "const": None})
    (step,) = report.scenario["steps"]
    assert step["body"] == "null"
    assert report.placeholders == []


def test_const_null_that_the_schema_forbids_is_not_an_example():
    report = _import_body(
        {
            "type": "object",
            "required": ["tag"],
            "properties": {"tag": {"type": "string", "const": None}},
        }
    )
    (step,) = report.scenario["steps"]
    assert step["body"] == {"tag": "string"}
    assert report.placeholders == []
