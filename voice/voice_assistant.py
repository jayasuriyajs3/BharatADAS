import threading
import queue
import time
import logging

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

class VoiceAssistant:
    def __init__(self, rate: int = 150, volume: float = 1.0, voice_index: int = 0):
        self.rate = rate
        self.volume = volume
        self.voice_index = voice_index
        
        self.speech_queue = queue.Queue()
        self.is_running = True
        self.last_announced = {}  # Maps message to timestamp to avoid repeat alerts
        
        self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.worker_thread.start()

    def _speech_worker(self):
        # Initialize pyttsx3 inside the worker thread to prevent COM multi-threading errors on Windows
        engine = None
        if pyttsx3 is not None:
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', self.rate)
                engine.setProperty('volume', self.volume)
                
                # Try setting specific voice if indices exist
                voices = engine.getProperty('voices')
                if voices and len(voices) > self.voice_index:
                    engine.setProperty('voice', voices[self.voice_index].id)
            except Exception as e:
                logging.error(f"Failed to initialize pyttsx3 voice engine: {e}")
                engine = None
        else:
            logging.warning("pyttsx3 package not found. Voice alerts will print to console only.")

        while self.is_running:
            try:
                # Wait for speech items with a timeout so the loop can check the shutdown flag
                message = self.speech_queue.get(timeout=1.0)
                if message is None:
                    break

                logging.info(f"TTS Announcing: '{message}'")
                
                if engine:
                    try:
                        # Speak block
                        engine.say(message)
                        engine.runAndWait()
                    except Exception as e:
                        logging.error(f"TTS speaking failure: {e}")
                else:
                    # Simulation printing output
                    print(f"[SPEACH SIMULATOR]: {message}")
                    time.sleep(1.0)
                
                self.speech_queue.task_done()
            except queue.Empty:
                continue

    def announce(self, message: str, cooldown_seconds: float = 5.0):
        """
        Enqueues a message for speech. Filters out repeat alerts within the cooldown window.
        """
        if not message:
            return

        current_time = time.time()
        # Clean up stale items in dict
        self.last_announced = {msg: ts for msg, ts in self.last_announced.items() if current_time - ts < cooldown_seconds}

        # Check if this exact message has been announced within the cooldown window
        if message in self.last_announced:
            return

        self.last_announced[message] = current_time
        self.speech_queue.put(message)

    def stop(self):
        """
        Stops the speech processing thread.
        """
        self.is_running = False
        self.speech_queue.put(None)  # Signal thread exit
        self.worker_thread.join(timeout=2.0)
        logging.info("Voice assistant worker thread stopped.")
