"""Hardware monitoring utilities with caching"""
import subprocess
import re
import logging
from functools import wraps

logger = logging.getLogger(__name__)

def get_hw_metrics():
    """Get CPU temperature and power consumption"""
    cpu_t, pwr = 0.0, 0.0
    try:
        result = subprocess.run(
            ["sensors"], 
            capture_output=True, 
            text=True, 
            timeout=5,
            check=False
        )
        
        if result.returncode != 0:
            logger.debug(f"sensors command failed with return code {result.returncode}")
            return cpu_t, pwr
            
        s = result.stdout
        temps = re.findall(r"Tctl:\s+\+?(\d+\.\d+)", s)
        if temps:
            cpu_t = sum(float(t) for t in temps) / len(temps)
        else:
            logger.debug("No CPU temperatures found in sensors output")
            
        p_m = re.search(r"power1:\s+(\d+\.\d+)\s+W", s)
        if p_m:
            pwr = float(p_m.group(1))
        else:
            logger.debug("No power reading found in sensors output")
            
    except subprocess.TimeoutExpired:
        logger.warning("sensors command timed out")
    except FileNotFoundError:
        logger.debug("sensors command not found - install lm-sensors")
    except Exception as e:
        logger.warning(f"Unexpected error reading hardware metrics: {e}")
        
    return cpu_t, pwr

def get_gpu_temp():
    """Get GPU temperature"""
    gpu_t = 0.0
    try:
        result = subprocess.run(
            ["rocm-smi", "--showtemp"], 
            capture_output=True, 
            text=True, 
            timeout=5,
            check=False
        )
        if result.returncode == 0:
            t_m = re.search(r"\(C\): (\d+\.\d+)", result.stdout)
            if t_m:
                gpu_t = float(t_m.group(1))
            else:
                logger.debug("No GPU temperature found in rocm-smi output")
        else:
            logger.debug(f"rocm-smi command failed with return code {result.returncode}")
    except subprocess.TimeoutExpired:
        logger.warning("rocm-smi command timed out")
    except FileNotFoundError:
        logger.debug("rocm-smi not found - GPU monitoring unavailable")
    except Exception as e:
        logger.warning(f"Unexpected error reading GPU temperature: {e}")
    return gpu_t

def get_gpu_utilization():
    """Get GPU utilization percentage"""
    gpu_util_pct = 0.0
    try:
        result = subprocess.run(
            ["rocm-smi", "-d", "0", "--showuse", "--json"], 
            capture_output=True, 
            text=True, 
            timeout=5, 
            check=False
        )
        if result.returncode == 0:
            try:
                import json
                data = json.loads(result.stdout)
                card0 = data.get("card0", {})
                gpu_use = card0.get("GPU use (%)", "0")
                if gpu_use:
                    gpu_util_pct = float(str(gpu_use).strip())
            except (json.JSONDecodeError, ValueError, KeyError, AttributeError):
                pass
        
        if gpu_util_pct == 0.0:
            result = subprocess.run(
                ["rocm-smi", "--showuse"], 
                capture_output=True, 
                text=True, 
                timeout=5, 
                check=False
            )
            if result.returncode == 0:
                util_match = re.search(r"GPU use\s*\(%\):\s*(\d+\.?\d*)", result.stdout, re.IGNORECASE | re.MULTILINE)
                if not util_match:
                    util_match = re.search(r"GPU\[.*?\]\s*GPU use\s*\(%\):\s*(\d+\.?\d*)", result.stdout, re.IGNORECASE | re.MULTILINE)
                if util_match:
                    gpu_util_pct = float(util_match.group(1).strip())
    except (subprocess.TimeoutExpired, FileNotFoundError, ValueError, IndexError, AttributeError) as e:
        logger.debug(f"Error reading GPU utilization: {e}")
    return gpu_util_pct

def cached_hw_metrics(cache, ttl=5):
    """Decorator to cache hardware metrics"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = f"hw_{func.__name__}"
            cached = cache.get(cache_key)
            if cached is not None:
                return cached
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout=ttl)
            return result
        return wrapper
    return decorator
