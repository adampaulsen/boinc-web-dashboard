"""Tests for BOINC utilities"""
import pytest
import sys
sys.path.insert(0, '/usr/local/lib/boinc-monitor')

from boinc_monitor.web.utils.boinc import run_boinc_cmd

def test_run_boinc_cmd():
    """Test BOINC command execution"""
    result = run_boinc_cmd(["--client_version"])
    assert result is not None

def test_get_applications():
    """Test application detection"""
    from boinc_monitor.web.utils.boinc import get_applications
    apps = get_applications()
    assert isinstance(apps, list)
