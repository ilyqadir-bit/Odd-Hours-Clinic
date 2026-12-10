# Odd Hours Clinic

Render **The Evening Shift**, a 116-second scripted game walkthrough featuring Nico and Ash. The doctor can be seen opening a guidebook, comparing conditions, searching by symptom and selecting treatments while a shared clock counts down. The second consultation switches from piano to a faster score as the waiting room fills.

This is an editable reconstruction of the video production source. Choices and cursor movements play according to the timeline. This package builds a fresh version of the film with the project's artwork and recordings. Typography, some controls and sound details differ from the original export.

## Render the video

On Linux, install FFmpeg with the H.264 encoder, Python 3.12, DejaVu fonts and URW Base 35 fonts. On Debian or Ubuntu the font packages are `fonts-dejavu-core fonts-dejavu-extra fonts-urw-base35`. From the folder containing this README:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python render.py
```

The result is **build/evening-shift.mp4**, 1280 × 720 at 20 fps with stereo audio. The render uses local files and requires no API keys.

On a Mac or other machine with Docker, use the included Linux environment:

```sh
docker build -t odd-hours-clinic .
mkdir -p build
docker run --rm -v "$PWD/build:/app/build" odd-hours-clinic
```

## Where to make an edit

| Goal | File | Example |
| --- | --- | --- |
| Change pacing | story.py | Modify a duration in TIMELINE. Scene start times and the clock are calculated from those durations. Leave enough time for each audio cue. |
| Change dialogue or the selected answer | story.py | Edit PANELS. Choices use zero-based indices. A selection of "book" sends the cursor to the Guidebook button. |
| Change a guidebook entry | story.py | Edit ENTRIES, which provides the symptoms and treatment shown on each of the three pages the doctor opens. |
| Change placement, colors, cursor or search | visuals.py | The guide, layout and frame functions draw the book, scenes and timed interactions. |
| Adjust recordings or music | audio.py | The cues list sets the input excerpt, start time, level and amount of music ducking. The faster score begins at the rush scene. |
| Change a character or room | assets/art/ | Replace one sprite or backdrop and render again. |

The art, patient voices and sound effects are included in the download. See [media credits and permissions](ASSETS.md) before publishing the media in a public repository. The Python code and documentation use the [MIT License](LICENSE).

## Put this on GitHub

Unzip this package. In an empty GitHub repository use **Add file → Upload files** and upload the contents of this folder, including the assets directory. Alternatively, run these commands in the extracted folder, substituting your own empty repository's URL:

```sh
git init -b main
git add .
git commit -m "Add Odd Hours Clinic walkthrough renderer"
git remote add origin https://github.com/YOUR-ACCOUNT/odd-hours-clinic.git
git push -u origin main
```

Game project credits from the class presentation: Alivia Peng, Renata Rosales-Verdugo, Ilyas Qadir, Cruz Morrison and Rakan Bandar.
