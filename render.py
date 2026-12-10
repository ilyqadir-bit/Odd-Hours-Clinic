"""Render The Evening Shift to build/evening-shift.mp4."""
import subprocess
import tempfile
from pathlib import Path
from audio import render_audio
from visuals import frame
from story import START, TIMELINE

def main():
    output = Path("build/evening-shift.mp4")
    output.parent.mkdir(exist_ok=True)
    fps = 20
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        audio = Path(work) / "mix.wav"
        movie = Path(work) / "shift.mp4"
        render_audio(audio)
        command = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720",
                   "-r",str(fps),"-i","-","-i",str(audio),"-map","0:v","-map","1:a","-c:v","libx264",
                   "-threads","4","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",
                   "-c:a","aac","-b:a","192k","-movflags","+faststart",str(movie)]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            try:
                for scene, duration in TIMELINE:
                    for n in range(duration*fps):
                        encoder.stdin.write(frame(scene, START[scene]+n/fps, duration).tobytes())
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("FFmpeg encoding failed")
        movie.replace(output)
    print(output.resolve())

if __name__ == "__main__":
    main()
