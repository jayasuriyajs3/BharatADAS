import time
import psutil

class SystemMetrics:
    def __init__(self, fps_window_size: int = 10):
        self.fps_window_size = fps_window_size
        self.frame_times = []
        self.latency_records = {
            "yolo": 0.0,
            "ocr": 0.0,
            "gps_query": 0.0,
            "total": 0.0
        }

    def update_fps(self):
        """
        Calculates moving-average FPS based on frame capture intervals.
        """
        current_time = time.time()
        self.frame_times.append(current_time)
        
        # Keep window size
        if len(self.frame_times) > self.fps_window_size:
            self.frame_times.pop(0)

    def get_fps(self) -> float:
        if len(self.frame_times) < 2:
            return 0.0
        
        total_time = self.frame_times[-1] - self.frame_times[0]
        if total_time == 0.0:
            return 0.0
            
        return (len(self.frame_times) - 1) / total_time

    def set_latency(self, metric_type: str, duration_sec: float):
        if metric_type in self.latency_records:
            # Save latency in milliseconds
            self.latency_records[metric_type] = duration_sec * 1000.0

    def get_latencies(self) -> dict:
        return self.latency_records

    @staticmethod
    def get_cpu_usage() -> float:
        try:
            return psutil.cpu_percent(interval=None)
        except Exception:
            return 0.0

    @staticmethod
    def get_ram_usage() -> tuple[float, float]:
        """
        Returns (percent_used, absolute_used_gb)
        """
        try:
            mem = psutil.virtual_memory()
            return mem.percent, mem.used / (1024.0 ** 3)
        except Exception:
            return 0.0, 0.0
