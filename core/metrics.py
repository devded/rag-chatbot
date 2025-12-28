import json
import os
import time
from datetime import datetime
from threading import Lock

class MetricsService:
    def __init__(self, data_dir: str):
        self.metrics_file = os.path.join(data_dir, 'metrics.json')
        self._lock = Lock()
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.metrics_file):
            with self._lock:
                with open(self.metrics_file, 'w') as f:
                    json.dump([], f)

    def log_interaction(self, query: str, answer: str, response_time: float, status: str, error_msg: str = None) -> str:
        """
        Logs a chat interaction.
        Returns the interaction ID.
        """
        interaction = {
            'id': f"{int(time.time() * 1000)}",
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'answer': answer,  # Consider hashing/truncating if privacy is a concern, but fine for local
            'response_time': response_time,
            'status': status, # 'success', 'error', 'rate_limit'
            'error_msg': error_msg,
            'feedback': None # 'up', 'down', or None
        }
        
        with self._lock:
            try:
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                data = []

            data.append(interaction)
            
            with open(self.metrics_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        return interaction['id']

    def log_feedback(self, interaction_id: str, feedback: str):
        """
        Updates the feedback for a specific interaction.
        feedback: 'up' or 'down'
        """
        with self._lock:
            try:
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
            except Exception:
                return

            for item in data:
                if item['id'] == interaction_id:
                    item['feedback'] = feedback
                    break
            
            with open(self.metrics_file, 'w') as f:
                json.dump(data, f, indent=2)

    def get_aggregate_stats(self):
        try:
            with open(self.metrics_file, 'r') as f:
                data = json.load(f)
        except Exception:
            return {
                'total_requests': 0,
                'avg_response_time': 0,
                'success_rate': 0,
                'positive_feedback_rate': 0
            }

        total = len(data)
        if total == 0:
             return {
                'total_requests': 0,
                'avg_response_time': 0,
                'success_rate': 0,
                'positive_feedback_rate': 0
            }

        success_count = sum(1 for d in data if d['status'] == 'success')
        total_time = sum(d['response_time'] for d in data if d['status'] == 'success')
        
        # Feedback analysis
        feedback_items = [d for d in data if d.get('feedback')]
        positive_feedback = sum(1 for d in feedback_items if d['feedback'] == 'up')
        
        avg_time = total_time / success_count if success_count > 0 else 0
        success_rate = (success_count / total) * 100
        pos_feedback_rate = (positive_feedback / len(feedback_items) * 100) if feedback_items else 0

        return {
            'total_requests': total,
            'avg_response_time': round(avg_time, 2),
            'success_rate': round(success_rate, 1),
            'positive_feedback_rate': round(pos_feedback_rate, 1),
            'feedback_count': len(feedback_items)
        }
