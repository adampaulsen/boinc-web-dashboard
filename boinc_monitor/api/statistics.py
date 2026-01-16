"""Statistics API with enhanced analytics"""
from flask import jsonify
import datetime as dt
from datetime import timedelta
import logging
from ..utils.database import get_db_connection

logger = logging.getLogger(__name__)

def get_statistics():
    """Get statistics with trend analysis and efficiency metrics"""
    try:
        with get_db_connection() as conn:
            now = dt.datetime.now()
            week_ago = now - timedelta(days=7)
            month_ago = now - timedelta(days=30)
            
            stats = {}
            
            # All-time statistics
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as count,
                    AVG(rac) as avg_rac,
                    AVG(gpu_temp) as avg_gpu_temp,
                    AVG(cpu_temp) as avg_cpu_temp,
                    AVG(power) as avg_power,
                    AVG(load) as avg_load,
                    MIN(rac) as min_rac,
                    MAX(rac) as max_rac,
                    MIN(timestamp) as first_record,
                    MAX(timestamp) as last_record
                FROM history
            """)
            row = cursor.fetchone()
            if row and row[0] > 0:
                stats['all_time'] = {
                    'count': row[0],
                    'avg_rac': round(row[1] or 0, 2),
                    'avg_gpu_temp': round(row[2] or 0, 2),
                    'avg_cpu_temp': round(row[3] or 0, 2),
                    'avg_power': round(row[4] or 0, 2),
                    'avg_load': round(row[5] or 0, 2),
                    'min_rac': round(row[6] or 0, 2),
                    'max_rac': round(row[7] or 0, 2),
                    'first_record': row[8],
                    'last_record': row[9]
                }
            
            # Weekly statistics
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as count,
                    AVG(rac) as avg_rac,
                    AVG(gpu_temp) as avg_gpu_temp,
                    AVG(cpu_temp) as avg_cpu_temp,
                    AVG(power) as avg_power,
                    AVG(load) as avg_load
                FROM history
                WHERE timestamp >= ?
            """, (week_ago.strftime('%Y-%m-%d %H:%M:%S'),))
            row = cursor.fetchone()
            if row and row[0] > 0:
                stats['weekly'] = {
                    'count': row[0],
                    'avg_rac': round(row[1] or 0, 2),
                    'avg_gpu_temp': round(row[2] or 0, 2),
                    'avg_cpu_temp': round(row[3] or 0, 2),
                    'avg_power': round(row[4] or 0, 2),
                    'avg_load': round(row[5] or 0, 2)
                }
            
            # Monthly statistics
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as count,
                    AVG(rac) as avg_rac,
                    AVG(gpu_temp) as avg_gpu_temp,
                    AVG(cpu_temp) as avg_cpu_temp,
                    AVG(power) as avg_power,
                    AVG(load) as avg_load
                FROM history
                WHERE timestamp >= ?
            """, (month_ago.strftime('%Y-%m-%d %H:%M:%S'),))
            row = cursor.fetchone()
            if row and row[0] > 0:
                stats['monthly'] = {
                    'count': row[0],
                    'avg_rac': round(row[1] or 0, 2),
                    'avg_gpu_temp': round(row[2] or 0, 2),
                    'avg_cpu_temp': round(row[3] or 0, 2),
                    'avg_power': round(row[4] or 0, 2),
                    'avg_load': round(row[5] or 0, 2)
                }
            
            # Daily averages for the last 7 days
            daily_stats = []
            for i in range(7):
                day_start = (now - timedelta(days=i+1)).replace(hour=0, minute=0, second=0)
                day_end = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0)
                cursor = conn.execute("""
                    SELECT 
                        DATE(timestamp) as date,
                        AVG(rac) as avg_rac,
                        AVG(gpu_temp) as avg_gpu_temp,
                        AVG(cpu_temp) as avg_cpu_temp,
                        AVG(power) as avg_power,
                        COUNT(*) as count
                    FROM history
                    WHERE timestamp >= ? AND timestamp < ?
                    GROUP BY DATE(timestamp)
                """, (day_start.strftime('%Y-%m-%d %H:%M:%S'), day_end.strftime('%Y-%m-%d %H:%M:%S')))
                row = cursor.fetchone()
                if row:
                    daily_stats.append({
                        'date': row[0],
                        'avg_rac': round(row[1] or 0, 2),
                        'avg_gpu_temp': round(row[2] or 0, 2),
                        'avg_cpu_temp': round(row[3] or 0, 2),
                        'avg_power': round(row[4] or 0, 2),
                        'count': row[5]
                    })
            stats['daily_trends'] = list(reversed(daily_stats))
            
            # Enhanced: Trend analysis
            if stats.get('weekly') and stats.get('monthly'):
                weekly_rac = stats['weekly'].get('avg_rac', 0)
                monthly_rac = stats['monthly'].get('avg_rac', 0)
                if monthly_rac > 0:
                    rac_trend = ((weekly_rac - monthly_rac) / monthly_rac) * 100
                    stats['trends'] = {
                        'rac_change_pct': round(rac_trend, 2),
                        'rac_trend': 'increasing' if rac_trend > 0 else 'decreasing'
                    }
            
            # Enhanced: Efficiency metrics
            if stats.get('weekly'):
                avg_rac = stats['weekly'].get('avg_rac', 0)
                avg_power = stats['weekly'].get('avg_power', 0)
                if avg_power > 0:
                    credits_per_kwh = (avg_rac * 24) / (avg_power / 1000) if avg_power > 0 else 0
                    stats['efficiency'] = {
                        'credits_per_kwh': round(credits_per_kwh, 2),
                        'rac_per_watt': round(avg_rac / avg_power, 4) if avg_power > 0 else 0
                    }
            
            return jsonify(stats)
    except Exception as e:
        logger.exception(f"Error getting statistics: {e}")
        return jsonify({"error": "Failed to get statistics"}), 500
