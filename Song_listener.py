import os
import asyncio
from yt_dlp import YoutubeDL
from io import BytesIO
from pydub import AudioSegment
from pydub.utils import which
import aiohttp
from shazamio import Shazam
import subprocess

ffmpeg_path = r"C:\ffmpeg\ffmpeg-7.1.1-full_build\bin\ffmpeg.exe"


def create_environ(ffmpegbin_path):
    os.environ["PATH"] = f"{ffmpegbin_path};" + os.environ["PATH"]
    os.environ["FFMPEG_BINARY"] = f"{ffmpegbin_path}" + r"\ffmpeg.exe"
    os.environ["FFPROBE_BINARY"] = f"{ffmpegbin_path}" + r"\ffprobe.exe"

AudioSegment.converter = which("ffmpeg")

async def reconocer_cancion_stream(link_youtube: str):

    ydl_opts = {
        "format": "bestaudio/best",
        "quiet": True,
        "noprogress": True,
        "no_warnings": True,
        "noplaylist": True,
        "outtmpl": "-",  # usar pipe
    }

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(link_youtube, download=True)
        audio_url = info['url']


    mp3_buffer = BytesIO()
    process = subprocess.Popen(
        [
            ffmpeg_path,
            "-ss", "20",
            "-i", audio_url,  # entrada desde URL directa
            "-t", "30",
            "-f", "mp3",
            "-ab", "200k",
            "-vn",
            "pipe:1"  # salida a stdout
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL
    )
    mp3_buffer.write(process.stdout.read())
    mp3_buffer.seek(0)



    shazam = Shazam()
    out = await shazam.recognize(mp3_buffer.read())
    print(out)

    # 4️⃣ Print results
    if "track" in out:
        track = out["track"]
        final_data = {}
        final_data["title"] = track.get("title")
        final_data["subtitle"] = track.get("subtitle")
        final_data["cover"] = track.get("images").get("coverart")
    else:
        final_data = {"title": "Unknown", "subtitle": "Unknown", "cover": "https://is1-ssl.mzstatic.com/image/thumb/Music116/v4/f0/b0/21/f0b021d2-8bfb-e2ff-93f9-17c64147f971/18UMGIM14845.rgb.jpg/400x400cc.jpg"}
    return final_data

if __name__ == "__main__":
    link = "https://www.youtube.com/watch?v=GX8Hg6kWQYI&list=RDGX8Hg6kWQYI&start_radio=1"  # change to your link
    create_environ("C:/ffmpeg/ffmpeg-7.1.1-full_build/bin")
    song = asyncio.run(reconocer_cancion_stream(link))
    print(song)