import cv2
import os
import time
import subprocess
import numpy as np
import sounddevice as sd
import soundfile as sf

from datetime import datetime


class VideoController:
    def __init__(
        self,
        save_folder="recorded_videos",
        countdown=3,
        fps=20.0,
        stop_hold_duration=1.5
    ):
        self.save_folder = save_folder
        self.countdown_duration = countdown
        self.fps = fps
        self.stop_hold_duration = stop_hold_duration

        self.countdown_start = None
        self.is_countdown = False
        self.is_recording = False

        self.video_writer = None
        self.video_path = None
        self.temp_video_path = None
        self.audio_path = None

        self.audio_stream = None
        self.audio_chunks = []
        self.audio_sample_rate = 44100
        self.audio_channels = 1
        self.audio_available = False

        self.fist_start_time = None

        os.makedirs(self.save_folder, exist_ok=True)

    # =====================================
    # COUNTDOWN
    # =====================================

    def start_countdown(self):
        if self.is_countdown or self.is_recording:
            return

        self.countdown_start = time.time()
        self.is_countdown = True

    def cancel_countdown(self):
        self.countdown_start = None
        self.is_countdown = False

    def get_countdown(self):
        if not self.is_countdown:
            return None

        elapsed = time.time() - self.countdown_start
        remaining = self.countdown_duration - elapsed

        if remaining <= 0:
            return 0

        return int(remaining) + 1

    # =====================================
    # AUDIO
    # =====================================

    def start_audio_recording(self):
        self.audio_chunks = []
        self.audio_available = False

        def audio_callback(indata, frames, time_info, status):
            if status:
                print("Audio status:", status)

            self.audio_chunks.append(indata.copy())

        try:
            self.audio_stream = sd.InputStream(
                samplerate=self.audio_sample_rate,
                channels=self.audio_channels,
                dtype="float32",
                callback=audio_callback
            )

            self.audio_stream.start()
            self.audio_available = True

            print("Perekaman audio dimulai!")

        except Exception as error:
            self.audio_stream = None
            self.audio_available = False

            print("Mikrofon tidak dapat digunakan:", error)

    def stop_audio_recording(self):
        if self.audio_stream is not None:
            try:
                self.audio_stream.stop()
                self.audio_stream.close()
            except Exception as error:
                print("Gagal menghentikan audio:", error)

            self.audio_stream = None

        if not self.audio_available or not self.audio_chunks:
            print("Audio tidak tersedia.")
            return False

        try:
            audio_data = np.concatenate(
                self.audio_chunks,
                axis=0
            )

            self.audio_path = self.video_path.replace(
                ".mp4",
                "_audio.wav"
            )

            sf.write(
                self.audio_path,
                audio_data,
                self.audio_sample_rate
            )

            self.audio_chunks = []

            print("Audio berhasil disimpan sementara!")
            return True

        except Exception as error:
            print("Gagal menyimpan audio:", error)
            return False

    # =====================================
    # MULAI REKAMAN
    # =====================================

    def start_recording(self, frame):
        height, width = frame.shape[:2]

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = f"video_{timestamp}.mp4"

        self.video_path = os.path.join(
            self.save_folder,
            filename
        )

        self.temp_video_path = self.video_path.replace(
            ".mp4",
            "_silent.mp4"
        )

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        self.video_writer = cv2.VideoWriter(
            self.temp_video_path,
            fourcc,
            self.fps,
            (width, height)
        )

        if not self.video_writer.isOpened():
            print("Gagal memulai perekaman video!")

            self.video_writer.release()
            self.video_writer = None

            return False

        self.is_recording = True
        self.fist_start_time = None

        self.cancel_countdown()

        # Mulai merekam suara
        self.start_audio_recording()

        print("Rekaman video dimulai!")
        return True

    # =====================================
    # SIMPAN FRAME
    # =====================================

    def record_frame(self, frame):
        if self.is_recording and self.video_writer is not None:
            self.video_writer.write(frame)

    # =====================================
    # GABUNG AUDIO DAN VIDEO
    # =====================================

    def merge_audio_video(self, audio_success):
        if not audio_success:
            os.replace(
                self.temp_video_path,
                self.video_path
            )

            print("Video disimpan tanpa audio.")
            return

        merged_path = self.video_path.replace(
            ".mp4",
            "_merged.mp4"
        )

        command = [
            "ffmpeg",
            "-y",
            "-i", self.temp_video_path,
            "-i", self.audio_path,
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-movflags", "+faststart",
            merged_path
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.returncode == 0 and os.path.exists(merged_path):
                os.replace(
                    merged_path,
                    self.video_path
                )

                print("Audio dan video berhasil digabung!")

            else:
                print("Gagal menggabungkan audio dan video.")
                print(result.stderr[-1500:])

                os.replace(
                    self.temp_video_path,
                    self.video_path
                )

        except Exception as error:
            print("Kesalahan FFmpeg:", error)

            if os.path.exists(self.temp_video_path):
                os.replace(
                    self.temp_video_path,
                    self.video_path
                )

        finally:
            for path in [
                self.temp_video_path,
                self.audio_path,
                merged_path
            ]:
                if path and os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass

    # =====================================
    # HENTIKAN REKAMAN
    # =====================================

    def stop_recording(self):
        if not self.is_recording:
            return False

        self.is_recording = False
        self.fist_start_time = None

        if self.video_writer is not None:
            self.video_writer.release()
            self.video_writer = None

        audio_success = self.stop_audio_recording()

        self.merge_audio_video(audio_success)

        print(f"Video berhasil disimpan: {self.video_path}")

        return True

    # =====================================
    # PROSES GESTURE
    # =====================================

    def update(self, frame, gesture):

        # Memulai countdown
        if (
            gesture == "LOVE"
            and not self.is_countdown
            and not self.is_recording
        ):
            self.start_countdown()

        # Membatalkan countdown
        elif (
            gesture == "THUMBS DOWN"
            and self.is_countdown
        ):
            self.cancel_countdown()
            return "CANCELLED"

        # Menghentikan rekaman dengan FIST
        if self.is_recording:

            if gesture == "FIST":

                if self.fist_start_time is None:
                    self.fist_start_time = time.time()

                elapsed = (
                    time.time() - self.fist_start_time
                )

                if elapsed >= self.stop_hold_duration:
                    self.stop_recording()
                    return "STOPPED"

            else:
                self.fist_start_time = None

            # Tetap simpan frame selama merekam
            self.record_frame(frame)

            return "RECORDING"

        # Proses countdown
        if self.is_countdown:
            countdown = self.get_countdown()

            if countdown == 0:
                success = self.start_recording(frame)

                if success:
                    return "RECORDING"

                return "FAILED"

            return countdown

        return None