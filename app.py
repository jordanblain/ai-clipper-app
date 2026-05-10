import streamlit as st
import os
import subprocess
import whisper
from yt_dlp import YoutubeDL

st.title("🎬 AI Clip Generator")

video_url = st.text_input("Paste YouTube Link")

if st.button("Generate Clips") and video_url:

    os.makedirs("clips", exist_ok=True)

    st.info("Downloading video...")

    ydl_opts = {'format': 'mp4', 'outtmpl': 'video.mp4'}
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([video_url])

    st.info("Transcribing audio...")

    model = whisper.load_model("base")
    result = model.transcribe("video.mp4")
    segments = result["segments"]

    keywords = ["no way", "crazy", "insane", "what", "bro", "lol"]

    clips = []

    for s in segments:
        text = s["text"].lower()
        if any(k in text for k in keywords):
            start = max(s["start"] - 2, 0)
            end = s["end"] + 2
            clips.append((start, end, s["text"]))

    if not clips:
        st.warning("No strong clips found — try another video.")
    else:
        st.success(f"Found {len(clips)} clips")

    for i, (start, end, text) in enumerate(clips[:5]):

        output = f"clips/clip_{i}.mp4"

        # CUT VIDEO
        subprocess.call([
            "ffmpeg",
            "-y",
            "-ss", str(start),
            "-to", str(end),
            "-i", "video.mp4",
            "-vf",
            f"scale=1080:1920,drawtext=text='{text[:60]}':fontsize=40:fontcolor=white:x=50:y=50",
            output
        ])

        st.video(output)
        st.download_button(
            label=f"Download Clip {i}",
            data=open(output, "rb"),
            file_name=f"clip_{i}.mp4"
        )

    st.success("Done!")
