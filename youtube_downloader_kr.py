# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import yt_dlp
import threading
import os
import sys

# 터미널 출력 인코딩 강제 설정 (윈도우용 한글 깨짐 방지)
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8')

class YouTubeDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("유튜브 다운로더 (YouTube Downloader)")
        self.root.geometry("600x450")
        self.root.resizable(False, False)

        # UI 스타일 설정
        style = ttk.Style()
        style.configure("TButton", padding=5, font=("Malgun Gothic", 10))
        style.configure("TLabel", padding=5, font=("Malgun Gothic", 10))

        # 메인 프레임
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 제목 레이블
        title_label = ttk.Label(main_frame, text="🚀 유튜브 동영상 다운로더", font=("Malgun Gothic", 18, "bold"))
        title_label.pack(pady=(0, 20))

        # URL 입력 섹션
        url_frame = ttk.Frame(main_frame)
        url_frame.pack(fill=tk.X, pady=5)
        ttk.Label(url_frame, text="동영상 URL:").pack(side=tk.LEFT)
        self.url_entry = ttk.Entry(url_frame)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        # 저장 경로 섹션
        path_frame = ttk.Frame(main_frame)
        path_frame.pack(fill=tk.X, pady=5)
        ttk.Label(path_frame, text="저장 위치:").pack(side=tk.LEFT)
        self.path_entry = ttk.Entry(path_frame)
        # 기본 다운로드 폴더 설정
        default_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.path_entry.insert(0, default_path)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        ttk.Button(path_frame, text="폴더 선택", command=self.browse_path).pack(side=tk.RIGHT)

        # 형식 선택 (Video / Audio)
        format_frame = ttk.LabelFrame(main_frame, text=" 다운로드 옵션 ", padding=10)
        format_frame.pack(fill=tk.X, pady=15)
        self.format_var = tk.StringVar(value="mp4")
        ttk.Radiobutton(format_frame, text="비디오 (MP4 - 고화질)", variable=self.format_var, value="mp4").pack(side=tk.LEFT, padx=20)
        ttk.Radiobutton(format_frame, text="오디오 (MP3 - 음악만)", variable=self.format_var, value="mp3").pack(side=tk.LEFT, padx=20)

        # 진행 상황 표시
        self.status_label = ttk.Label(main_frame, text="대기 중...", foreground="gray")
        self.status_label.pack(pady=(10, 5))
        self.progress = ttk.Progressbar(main_frame, orient=tk.HORIZONTAL, length=400, mode='determinate')
        self.progress.pack(fill=tk.X, pady=5)

        # 다운로드 버튼
        self.download_btn = ttk.Button(main_frame, text="다운로드 시작", command=self.start_download_thread)
        self.download_btn.pack(pady=20)

    def browse_path(self):
        path = filedialog.askdirectory()
        if path:
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, path)

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%').replace('%','')
            try:
                self.progress['value'] = float(p)
                speed = d.get('_speed_str', '알 수 없음')
                self.status_label.config(text=f"다운로드 중... {d.get('_percent_str', '0%')} (속도: {speed})", foreground="blue")
                self.root.update_idletasks()
            except ValueError:
                pass
        elif d['status'] == 'finished':
            self.progress['value'] = 100
            self.status_label.config(text="파일 변환 및 저장 중... 잠시만 기다려주세요.", foreground="orange")

    def start_download_thread(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("경고", "유튜브 URL을 입력해 주세요.")
            return
        
        self.download_btn.config(state=tk.DISABLED)
        threading.Thread(target=self.download_video, daemon=True).start()

    def download_video(self):
        url = self.url_entry.get().strip()
        save_path = self.path_entry.get().strip()
        fmt = self.format_var.get()

        # yt-dlp 옵션 설정
        ydl_opts = {
            'progress_hooks': [self.progress_hook],
            'outtmpl': f'{save_path}/%(title)s.%(ext)s',
            'quiet': True,
            'no_warnings': True,
        }

        if fmt == 'mp3':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            # 최대한 MP4 포맷으로 고화질 다운로드
            ydl_opts.update({
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            })

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            self.status_label.config(text="✅ 다운로드 완료!", foreground="green")
            messagebox.showinfo("완료", "동영상이 성공적으로 저장되었습니다.")
        except Exception as e:
            self.status_label.config(text="❌ 오류 발생", foreground="red")
            messagebox.showerror("오류", f"다운로드 중 오류가 발생했습니다:\n{str(e)}")
        finally:
            self.download_btn.config(state=tk.NORMAL)
            self.progress['value'] = 0

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloader(root)
    root.mainloop()
