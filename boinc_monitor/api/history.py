"""Historical data API endpoints"""
from flask import jsonify
import logging
from ..utils.database import get_db_connection

logger = logging.getLogger(__name__)

def get_history():
    """Get historical data for charts"""
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT timestamp, cpu_temp, power, gpu_temp FROM history ORDER BY timestamp DESC LIMIT 60"
            )
            data = list(cursor.fetchall())[::-1]
            
            if not data:
                return jsonify({"labels": [], "cpu": [], "pwr": [], "gpu_temp": []})
            
            labels = [r[0].split(" ")[1] if " " in r[0] else r[0] for r in data]
            cpu = [r[1] for r in data]
            pwr = [r[2] for r in data]
            gpu_temp = [r[3] if r[3] is not None else 0 for r in data]
            return jsonify({"labels": labels, "cpu": cpu, "pwr": pwr, "gpu_temp": gpu_temp})
    except Exception as e:
        logger.exception(f"Error in get_history: {e}")
        return jsonify({"error": "Database error"}), 500
