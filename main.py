import os
import re
import threading
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.utils import platform

# Warna latar belakang Dark Mode
Window.clearcolor = (0.08, 0.08, 0.09, 1)


class YTDLPAndroidApp(App):
    def build(self):
        self.title = "YT-DLP Studio"

        # Minta izin penyimpanan otomatis saat dibuka di Android
        if platform == 'android':
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE,
                Permission.INTERNET
            ])

        root = BoxLayout(orientation='vertical', padding=20, spacing=12)

        # Header
        root.add_widget(Label(
            text="YT-DLP Studio Downloader",
            font_size='22sp', bold=True, size_hint_y=None, height=40,
            color=(0.3, 0.65, 1, 1)
        ))

        # Input Link
        self.input_link = TextInput(
            hint_text="Tempel link video (YouTube, TikTok, IG)...",
            multiline=False, size_hint_y=None, height=48,
            background_color=(0.16, 0.16, 0.18, 1), foreground_color=(1, 1, 1, 1)
        )
        root.add_widget(self.input_link)

        # Custom Nama File
        self.input_nama = TextInput(
            hint_text="Nama file opsional (kosongkan = judul asli)",
            multiline=False, size_hint_y=None, height=48,
            background_color=(0.16, 0.16, 0.18, 1), foreground_color=(1, 1, 1, 1)
        )
        root.add_widget(self.input_nama)

        # Pilihan Mode / Kualitas
        self.spinner_mode = Spinner(
            text="Video Terbaik (Auto)",
            values=("Video Terbaik (Auto)", "Maksimal 1080p", "Maksimal 720p", "Audio Saja (M4A/MP3)"),
            size_hint_y=None, height=48,
            background_color=(0.2, 0.2, 0.24, 1)
        )
        root.add_widget(self.spinner_mode)

        # Baris Dubbing + Tombol Cek Dubbing
        dub_box = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=48)
        self.spinner_audio = Spinner(
            text="Audio: Default (Asli)",
            values=("Audio: Default (Asli)", "id (Indonesia)", "en (English)", "ja (Japanese)"),
            background_color=(0.2, 0.2, 0.24, 1)
        )
        self.btn_cek_dub = Button(
            text="Cek Dubbing", size_hint_x=0.42,
            background_color=(0.42, 0.1, 0.6, 1), bold=True
        )
        self.btn_cek_dub.bind(on_press=self.mulai_cek_dubbing)
        dub_box.add_widget(self.spinner_audio)
        dub_box.add_widget(self.btn_cek_dub)
        root.add_widget(dub_box)

        # Pilihan Subtitle
        self.spinner_sub = Spinner(
            text="Subtitle: Tanpa Subtitle",
            values=("Subtitle: Tanpa Subtitle", "id (Indonesia)", "en (English)", "id,en (Indo & Eng)"),
            size_hint_y=None, height=48,
            background_color=(0.2, 0.2, 0.24, 1)
        )
        root.add_widget(self.spinner_sub)

        # Tombol Download Utama
        self.btn_download = Button(
            text="MULAI DOWNLOAD", size_hint_y=None, height=54,
            background_color=(0.1, 0.46, 0.82, 1), bold=True, font_size='16sp'
        )
        self.btn_download.bind(on_press=self.mulai_download)
        root.add_widget(self.btn_download)

        # Area Log Output (Scrollable)
        scroll = ScrollView(size_hint=(1, 1))
        self.lbl_log = Label(
            text="Siap mendownload ke folder Download/yt...\n",
            size_hint_y=None, halign='left', valign='top',
            font_size='12sp', color=(0.2, 0.95, 0.4, 1)
        )
        self.lbl_log.bind(texture_size=self.lbl_log.setter('size'))
        self.lbl_log.bind(width=lambda *x: setattr(self.lbl_log, 'text_size', (self.lbl_log.width, None)))
        scroll.add_widget(self.lbl_log)
        root.add_widget(scroll)

        return root

    def log(self, pesan):
        Clock.schedule_once(lambda dt: setattr(self.lbl_log, 'text', self.lbl_log.text + str(pesan) + "\n"))

    def mulai_cek_dubbing(self, instance):
        link = self.input_link.text.strip()
        if not link:
            self.log("[!] Tempel link video dulu sebelum cek dubbing.")
            return
        threading.Thread(target=self.proses_cek_dub, args=(link,), daemon=True).start()

    def proses_cek_dub(self, link):
        import yt_dlp
        self.log("> Memindai bahasa dubbing yang tersedia...")
        try:
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(link, download=False)
                langs = set()
                for f in info.get('formats', []):
                    lang = f.get('language')
                    if lang and f.get('vcodec') == 'none':
                        langs.add(lang)
                if langs:
                    opsi = ["Audio: Default (Asli)"] + [f"{l} (Dubbed/Track)" for l in sorted(langs)]
                    Clock.schedule_once(lambda dt: setattr(self.spinner_audio, 'values', opsi))
                    daftar_bahasa = ", ".join(sorted(langs))
                    self.log(f"[SUKSES] Ditemukan bahasa audio: {daftar_bahasa}")
                else:
                    self.log("[INFO] Tidak ada pilihan multi-dubbing di video ini.")
        except Exception as e:
            self.log(f"[ERROR] Gagal cek dubbing: {e}")

    def mulai_download(self, instance):
        link = self.input_link.text.strip()
        if not link:
            self.log("[!] Masukkan link video terlebih dahulu!")
            return
        self.btn_download.disabled = True
        self.btn_download.text = "SEDANG MENDOWNLOAD..."
        threading.Thread(target=self.proses_download, args=(link,), daemon=True).start()

    def proses_download(self, link):
        import yt_dlp
        folder = "/storage/emulated/0/Download/yt" if platform == 'android' else os.path.expanduser("~/Downloads/yt")
        os.makedirs(folder, exist_ok=True)

        nama_custom = self.input_nama.text.strip()
        nama_bersih = re.sub(r'[\\/*?:"<>|]', '', nama_custom) if nama_custom else ""
        template_nama = f"{nama_bersih}.%(ext)s" if nama_bersih else "%(title)s.%(ext)s"

        # Hook untuk menampilkan progres persen di layar HP
        def progress_hook(d):
            if d['status'] == 'downloading':
                persen = d.get('_percent_str', '').strip()
                speed = d.get('_speed_str', '').strip()
                self.log(f"Downloading: {persen} ({speed})")
            elif d['status'] == 'finished':
                self.log("[PROSES] Download selesai, menyimpan file...")

        ydl_opts = {
            'outtmpl': os.path.join(folder, template_nama),
            'progress_hooks': [progress_hook],
            'quiet': True,
            'no_warnings': True,
        }

        # Pengaturan Bahasa Audio (Dubbing)
        pilihan_audio = self.spinner_audio.text
        kode_aud = pilihan_audio.split(" ")[0] if not pilihan_audio.startswith("Audio:") else None
        aud_filter = f"bestaudio[language^={kode_aud}]/bestaudio" if kode_aud else "bestaudio"

        mode = self.spinner_mode.text
        if "1080p" in mode:
            ydl_opts['format'] = f"best[height<=1080][ext=mp4]/bestvideo[height<=1080]+{aud_filter}/best"
        elif "720p" in mode:
            ydl_opts['format'] = f"best[height<=720][ext=mp4]/bestvideo[height<=720]+{aud_filter}/best"
        elif "Audio" in mode:
            ydl_opts['format'] = aud_filter
        else:
            ydl_opts['format'] = f"best[ext=mp4]/bestvideo+{aud_filter}/best"

        # Pengaturan Subtitle
        pilihan_sub = self.spinner_sub.text
        if not pilihan_sub.startswith("Subtitle:"):
            kode_sub = pilihan_sub.split(" ")[0].split(",")
            ydl_opts['writesubtitles'] = True
            ydl_opts['writeautomaticsub'] = True
            ydl_opts['subtitleslangs'] = kode_sub

        try:
            self.log(f"> Memulai download ke {folder}...")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([link])
            self.log("[SUKSES] File berhasil tersimpan!\n")
        except Exception as e:
            self.log(f"[ERROR] Gagal: {e}\n")
        finally:
            Clock.schedule_once(lambda dt: setattr(self.btn_download, 'disabled', False))
            Clock.schedule_once(lambda dt: setattr(self.btn_download, 'text', "MULAI DOWNLOAD"))


if __name__ == "__main__":
    YTDLPAndroidApp().run()
