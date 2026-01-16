"""API Documentation using OpenAPI/Swagger"""
from flask import render_template_string
import logging
import json

logger = logging.getLogger(__name__)

def get_api_docs():
    """Return OpenAPI/Swagger documentation"""
    docs = {
        "openapi": "3.0.0",
        "info": {
            "title": "BOINC Monitor API",
            "version": "1.0.0",
            "description": "REST API for BOINC monitoring and management"
        },
        "servers": [{"url": "http://localhost:5000", "description": "Local server"}],
        "paths": {
            "/api/v1/data": {
                "get": {
                    "summary": "Get current BOINC data",
                    "responses": {"200": {"description": "Success"}}
                }
            },
            "/api/v1/statistics": {
                "get": {
                    "summary": "Get statistics with trend analysis",
                    "responses": {"200": {"description": "Success"}}
                }
            },
            "/api/v1/tasks": {
                "get": {
                    "summary": "Get tasks with filtering and search",
                    "parameters": [
                        {"name": "filter", "in": "query", "schema": {"type": "string"}},
                        {"name": "search", "in": "query", "schema": {"type": "string"}}
                    ],
                    "responses": {"200": {"description": "Success"}}
                }
            }
        }
    }
    
    swagger_html = f"""<!DOCTYPE html>
<html>
<head>
    <title>BOINC Monitor API Documentation</title>
    <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@4.5.0/swagger-ui.css" />
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@4.5.0/swagger-ui-bundle.js"></script>
    <script>
        const spec = {json.dumps(docs)};
        SwaggerUIBundle({{
            spec: spec,
            dom_id: '#swagger-ui',
        }});
    </script>
</body>
</html>"""
    return render_template_string(swagger_html)
