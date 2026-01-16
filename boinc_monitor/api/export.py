"""Data export API endpoints"""
from flask import jsonify, Response
import csv
import io
import logging
from ..utils.database import get_db_connection

logger = logging.getLogger(__name__)

def export_csv():
    """Export historical data as CSV"""
    try:
        output = io.StringIO()
        writer = csv.writer(output)
        
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT timestamp, rac, gpu_temp, cpu_temp, load, power FROM history ORDER BY timestamp DESC"
            )
            
            writer.writerow(['Timestamp', 'RAC', 'GPU Temp (°C)', 'CPU Temp (°C)', 'Load', 'Power (W)'])
            
            for row in cursor.fetchall():
                writer.writerow(row)
        
        output.seek(0)
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=boinc_history.csv'}
        )
    except Exception as e:
        logger.exception(f"Error exporting CSV: {e}")
        return jsonify({"error": "Failed to export CSV"}), 500

def export_json():
    """Export historical data as JSON"""
    try:
        with get_db_connection() as conn:
            conn.row_factory = lambda cursor, row: {
                'timestamp': row[0],
                'rac': row[1],
                'gpu_temp': row[2],
                'cpu_temp': row[3],
                'load': row[4],
                'power': row[5]
            }
            cursor = conn.execute(
                "SELECT timestamp, rac, gpu_temp, cpu_temp, load, power FROM history ORDER BY timestamp DESC"
            )
            
            data = []
            for row in cursor.fetchall():
                data.append(row)
            
            return jsonify({"data": data, "count": len(data)})
    except Exception as e:
        logger.exception(f"Error exporting JSON: {e}")
        return jsonify({"error": "Failed to export JSON"}), 500
