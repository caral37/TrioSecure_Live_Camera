import os
import sys
import datetime

# Ensure src in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.database.manager import get_db_connection

class ReportingMonitor:
    """
    Tracks authentication events, flags anomalies, and generates reports.
    """
    @staticmethod
    def log_event(event_type, details):
        """Generic event logger for administrative tracking."""
        log_file = "system_events.log"
        timestamp = datetime.datetime.now().isoformat()
        with open(log_file, "a") as f:
            f.write(f"[{timestamp}] {event_type}: {details}\n")

    @staticmethod
    def get_summary_report():
        """Generates a summary of recent authentication activities."""
        conn = get_db_connection()
        c = conn.cursor()
        try:
            c.execute("SELECT auth_result, COUNT(*) FROM biometric_system GROUP BY auth_result")
            stats = c.fetchall()
            
            c.execute("SELECT username, match_score, auth_result FROM biometric_system LIMIT 10")
            recent = c.fetchall()
            
            return {
                "stats": dict(stats),
                "recent_attempts": recent
            }
        finally:
            conn.close()

    @staticmethod
    def delete_user(username):
        """Removes a user and their biometric data from the system."""
        conn = get_db_connection()
        c = conn.cursor()
        try:
            c.execute("DELETE FROM biometric_system WHERE username=?", (username,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting user: {e}")
            return False
        finally:
            conn.close()
