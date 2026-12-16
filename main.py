import os
import re
import threading
from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import platform

# Latar belakang Dark Slate modern
Window.clearcolor = (0.07, 0.08, 0.10, 1)


# Logger kustom untuk mencegah error "'str' object has no attribute 'write'" di Android
class LeonLogger:
    def __init__(self, log_callback):
        self.log_callback = log_callback

    def debug(self, msg):
        if msg.startswith('[debug] '):
            return
        if '[download]' in msg or '[Merger]' in msg or '[ExtractAudio]' in msg:
            self.log_callback(msg)

    def info(self, msg):
        self.log_callback(msg)

    def warning(self, msg):
        self.log_callback(f"[WARN] {msg}")

    def error(self, msg):
        self.log_callback(f"[ERR] {msg}")


class CardBox(BoxLayout):
    """Kontainer kartu membulat untuk mengelompokkan elemen UI"""
    def __init__(self, bg_color=(0.12, 0.13, 0.17, 1), radius=14, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color
        self.radius = dp(radius)
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class ModernButton(Button):
    """Tombol membulat dengan warna bersih"""
    def __init__(self, bg_color=(0.15, 0.45, 0.95, 1), radius=12, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)
        self.bg_color = bg_color
        self.radius = dp(radius)
        with self.canvas.before:
            self.color_inst = Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
        self.bind(pos=self._update_rect, size=self._update_rect, state=self._update_state)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def _update_state(self, instance, value):
        if value == 'down':
            self.color_inst.rgba = (self.bg_color[0] * 0.75, self.bg_color[1] * 0.75, self.bg_color[2] * 0.75, 1)
        else:
            self.color_inst.rgba = self.bg_color


class ModernSpinner(Spinner):
    """Dropdown pilihan dengan tampilan rata dan teks proporsional"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0.17, 0.19, 0.25, 1)
        self.color = (0.95, 0.96, 0.98, 1)
        self.font_size = sp(14)


class LeonYTDWApp(App):
    def build(self):
        self.title = "Leon YTDW"

        if platform == 'android':
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE,
                Permission.INTERNET
            ])

        root = BoxLayout(orientation='vertical', padding=[dp(16), dp(28), dp(16), dp(16)], spacing=dp(12))

        # --- HEADER ---
        header_box = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(58), spacing=dp(2))
        lbl_title = Label(
            text="Leon YTDW",
            font_size=sp(24), bold=True, color=(0.35, 0.68, 1.0, 1),
            halign='left', valign='middle'
        )
        lbl_title.bind(size=lbl_title.setter('text_size'))

        lbl_sub = Label(
            text="Based on yt-dlp • YouTube, TikTok & IG Downloader",
            font_size=sp(12), color=(0.6, 0.65, 0.75, 1),
            halign='left', valign='middle'
        )
        lbl_sub.bind(size=lbl_sub.setter('text_size'))
        header_box.add_widget(lbl_title)
        header_box.add_widget(lbl_sub)
        root.add_widget(header_box)

        # --- KARTU INPUT URL & NAMA ---
        input_card = CardBox(orientation='vertical', padding=dp(12), spacing=dp(10), size_hint_y=None, height=dp(126))

        link_row = BoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(46))
        self.input_link = TextInput(
            hint_text="Tempel link video di sini...",
            multiline=False, font_size=sp(14),
            padding=[dp(12), dp(13), dp(12), dp(10)],
            background_normal='', background_active='',
            background_color=(0.17, 0.19, 0.25, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.55, 0.58, 0.65, 1),
            cursor_color=(0.35, 0.68, 1.0, 1)
        )
        btn_paste = ModernButton(
            text="Tempel", size_hint_x=None, width=dp(76),
            font_size=sp(13), bold=True, bg_color=(0.24, 0.28, 0.38, 1), radius=10
        )
        btn_paste.bind(on_press=self.tempel_link)
        link_row.add_widget(self.input_link)
        link_row.add_widget(btn_paste)

        self.input_nama = TextInput(
            hint_text="Nama file custom (opsional)...",
            multiline=False, font_size=sp(14),
            padding=[dp(12), dp(13), dp(12), dp(10)],
            background_normal='', background_active='',
            background_color=(0.17, 0.19, 0.25, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.55, 0.58, 0.65, 1),
            cursor_color=(0.35, 0.68, 1.0, 1),
            size_hint_y=None, height=dp(46)
        )

        input_card.add_widget(link_row)
        input_card.add_widget(self.input_nama)
        root.add_widget(input_card)

        # --- KARTU PENGATURAN FORMAT ---
        opt_card = CardBox(orientation='vertical', padding=dp(12), spacing=dp(10), size_hint_y=None, height=dp(178))

        self.spinner_mode = ModernSpinner(
            text="Video Terbaik (Auto)",
            values=("Video Terbaik (Auto)", "Maksimal 1080p", "Maksimal 720p", "Audio Saja (M4A/MP3)"),
            size_hint_y=None, height=dp(44)
        )

        dub_box = BoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(44))
        self.spinner_audio = ModernSpinner(
            text="Audio: Default (Asli)",
            values=("Audio: Default (Asli)", "id (Indonesia)", "en (English)", "ja (Japanese)")
        )
        self.btn_cek_dub = ModernButton(
            text="Cek Dub", size_hint_x=None, width=dp(95),
            font_size=sp(13), bold=True, bg_color=(0.45, 0.22, 0.72, 1), radius=10
        )
        self.btn_cek_dub.bind(on_press=self.mulai_cek_dubbing)
        dub_box.add_widget(self.spinner_audio)
        dub_box.add_widget(self.btn_cek_dub)

        self.spinner_sub = ModernSpinner(
            text="Subtitle: Tanpa Subtitle",
            values=("Subtitle: Tanpa Subtitle", "id (Indonesia)", "en (English)", "id,en (Indo & Eng)"),
            size_hint_y=None, height=dp(44)
        )

        opt_card.add_widget(self.spinner_mode)
        opt_card.add_widget(dub_box)
        opt_card.add_widget(self.spinner_sub)
        root.add_widget(opt_card)

        # --- TOMBOL DOWNLOAD UTAMA ---
        self.btn_download = ModernButton(
            text="MULAI DOWNLOAD", size_hint_y=None, height=dp(52),
            bg_color=(0.12, 0.50, 0.92, 1), bold=True, font_size=sp(15), radius=12
        )
        self.btn_download.bind(on_press=self.mulai_download)
        root.add_widget(self.btn_download)

        # --- KARTU CONSOLE LOG ---
        log_card = CardBox(orientation='vertical', padding=dp(12), bg_color=(0.09, 0.10, 0.13, 1))
        self.scroll = ScrollView(size_hint=(1, 1))
        self.lbl_log = Label(
            text="Leon YTDW siap digunakan.\nOutput folder: Download/yt\n",
            size_hint_y=None, halign='left', valign='top',
            font_size=sp(12), color=(0.30, 0.90, 0.55, 1)
        )
        self.lbl_log.bind(texture_size=self._update_log_height)
        self.lbl_log.bind(width=lambda *x: setattr(self.lbl_log, 'text_size', (self.lbl_log.width, None)))
        self.scroll.add_widget(self.lbl_log)
        log_card.add_widget(self.scroll)
        root.add_widget(log_card)

        return root

    def _update_log_height(self, instance, size):
        instance.height = size[1]
        self.scroll.scroll_y = 0

    def tempel_link(self, instance):
        teks = Clipboard.paste()
        if teks:
            self.input_link.text = teks.strip()
            self.log("[INFO] Link ditempel dari clipboard.")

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
        self.log("> Memindai bahasa audio yang tersedia...")
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'noprogress': True,
            'logger': LeonLogger(self.log),
            'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(link, download=False)
                langs = set()
                for f in info.get('formats', []):
                    lang = f.get('language')
                    if lang and f.get('vcodec') == 'none':
                        langs.add(lang)
                if langs:
                    opsi = ["Audio: Default (Asli)"] + [f"{l} (Dubbed/Track)" for l in sorted(langs)]
                    Clock.schedule_once(lambda dt: setattr(self.spinner_audio, 'values', opsi))
                    daftar = ", ".join(sorted(langs))
                    self.log(f"[SUKSES] Bahasa audio ditemukan: {daftar}")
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
        try:
            os.makedirs(folder, exist_ok=True)
        except Exception as e:
            self.log(f"[ERROR] Gagal membuat folder (cek izin penyimpanan): {e}")
            Clock.schedule_once(lambda dt: setattr(self.btn_download, 'disabled', False))
            Clock.schedule_once(lambda dt: setattr(self.btn_download, 'text', "MULAI DOWNLOAD"))
            return

        nama_custom = self.input_nama.text.strip()
        nama_bersih = re.sub(r'[\\/*?:"<>|]', '', nama_custom) if nama_custom else ""
        template_nama = f"{nama_bersih}.%(ext)s" if nama_bersih else "%(title)s.%(ext)s"

        last_percent = [""]

        def progress_hook(d):
            if d['status'] == 'downloading':
                persen = re.sub(r'\x1b\[[0-9;]*m', '', d.get('_percent_str', '')).strip()
                speed = re.sub(r'\x1b\[[0-9;]*m', '', d.get('_speed_str', '')).strip()
                if persen != last_percent[0]:
                    last_percent[0] = persen
                    self.log(f"Downloading: {persen} ({speed})")
            elif d['status'] == 'finished':
                self.log("[PROSES] Download selesai, menyimpan file...")

        ydl_opts = {
            'outtmpl': os.path.join(folder, template_nama),
            'progress_hooks': [progress_hook],
            'logger': LeonLogger(self.log),
            'quiet': True,
            'no_warnings': True,
            'noprogress': True,
            'no_color': True,
            'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        }

        # Format tunggal (video+audio menyatu) agar tidak memicu error ffmpeg
        pilihan_audio = self.spinner_audio.text
        kode_aud = pilihan_audio.split(" ")[0] if not pilihan_audio.startswith("Audio:") else None

        mode = self.spinner_mode.text
        if "Audio" in mode:
            ydl_opts['format'] = f"bestaudio[language^={kode_aud}]/bestaudio" if kode_aud else "bestaudio[ext=m4a]/bestaudio"
        elif "1080p" in mode:
            ydl_opts['format'] = "best[height<=1080][ext=mp4]/best[height<=1080]/best"
        elif "720p" in mode:
            ydl_opts['format'] = "best[height<=720][ext=mp4]/best[height<=720]/best"
        else:
            if kode_aud:
                ydl_opts['format'] = f"best[language^={kode_aud}][ext=mp4]/best[language^={kode_aud}]/best[ext=mp4]/best"
            else:
                ydl_opts['format'] = "best[ext=mp4]/best"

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
    LeonYTDWApp().run()
= 'none':
                        langs.add(lang)
                if langs:
                    opsi = ["Audio: Default (Asli)"] + [f"{l} (Dubbed/Track)" for l in sorted(langs)]
                    Clock.schedule_once(lambda dt: setattr(self.spinner_audio, 'values', opsi))
                    daftar = ", ".join(sorted(langs))
                    self.log(f"[SUKSES] Bahasa audio ditemukan: {daftar}")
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
        try:
            os.makedirs(folder, exist_ok=True)
        except Exception as e:
            self.log(f"[ERROR] Gagal membuat folder (cek izin penyimpanan): {e}")
            Clock.schedule_once(lambda dt: setattr(self.btn_download, 'disabled', False))
            Clock.schedule_once(lambda dt: setattr(self.btn_download, 'text', "MULAI DOWNLOAD"))
            return

        nama_custom = self.input_nama.text.strip()
        nama_bersih = re.sub(r'[\\/*?:"<>|]', '', nama_custom) if nama_custom else ""
        template_nama = f"{nama_bersih}.%(ext)s" if nama_bersih else "%(title)s.%(ext)s"

        last_percent = [""]

        def progress_hook(d):
            if d['status'] == 'downloading':
                persen = re.sub(r'\x1b\[[0-9;]*m', '', d.get('_percent_str', '')).strip()
                speed = re.sub(r'\x1b\[[0-9;]*m', '', d.get('_speed_str', '')).strip()
                if persen != last_percent[0]:
                    last_percent[0] = persen
                    self.log(f"Downloading: {persen} ({speed})")
            elif d['status'] == 'finished':
                self.log("[PROSES] Download selesai, menyimpan file...")

        ydl_opts = {
            'outtmpl': os.path.join(folder, template_nama),
            'progress_hooks': [progress_hook],
            'logger': YTDLPLogger(self.log),
            'quiet': True,
            'no_warnings': True,
            'noprogress': True,
            'no_color': True,
        }

        # Pengaturan Bahasa Audio (Dubbing)
        pilihan_audio = self.spinner_audio.text
        kode_aud = pilihan_audio.split(" ")[0] if not pilihan_audio.startswith("Audio:") else None
        aud_filter = f"bestaudio[language^={kode_aud}]/bestaudio" if kode_aud else "bestaudio"

        # Catatan: di Android tanpa binary ffmpeg, pilih format tunggal (best[ext=mp4]) agar langsung punya video+audio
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
