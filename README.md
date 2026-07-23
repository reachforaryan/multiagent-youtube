# Multiagent YouTube

Generates YouTube Shorts from a single topic — writes and checks the script, creates voiceover, generates scene images and a thumbnail, adds subtitles, builds the final video, and writes SEO metadata.

## Tech Stack

- **Python 3.12+** & **Poetry**
- **LangGraph / LangChain** – workflow orchestration
- **OpenAI** – script, SEO, and image generation (`gpt-4o-mini`, `gpt-image-1-mini`)
- **ElevenLabs** – voiceover audio
- **OpenAI Whisper** – local subtitle generation
- **MoviePy & FFmpeg** – video assembly
- **DuckDuckGo Search** – fact-checking during script review

## Prerequisites

- Python `>= 3.12`
- [Poetry](https://python-poetry.org/docs/#installation)
- [FFmpeg](https://ffmpeg.org/download.html) installed and on your `PATH`
- An [OpenAI API key](https://platform.openai.com/api-keys)
- An [ElevenLabs API key](https://elevenlabs.io/)

## Setup

1. **Install dependencies**

   ```bash
   poetry install
   ```

2. **Add your API keys**

   ```bash
   cp .env.example .env
   ```

   Update `.env`:

   ```env
   OPENAI_API_KEY="sk-..."
   ELEVENLABS_API_KEY="..."
   ```

3. **Set your topic and options**

   Edit `config.yaml` to change the video `topic`, ElevenLabs `voice_id`, or OpenAI models.

4. **Run**

   ```bash
   poetry run python main.py
   ```

## Output

Generated files are saved under `scripts/<video-slug>/`:

- `script.txt` – final script
- `<video-slug>.mp3` – voiceover audio
- `images/thumbnail.png` – video thumbnail
- `images/frames/scene_*.png` – scene images
- `<video-slug>.mp4` – final Short with subtitles

Logs are written to `logs/`.

## License

See [LICENSE](LICENSE).
