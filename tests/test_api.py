"""Tests for API endpoints"""
import pytest
import sys
sys.path.insert(0, '/usr/local/lib/boinc-monitor')

def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert 'status' in data

def test_data_endpoint_requires_auth(client):
    """Test that /data requires authentication"""
    response = client.get('/data')
    assert response.status_code == 401
