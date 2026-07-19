# Multiagent YouTube

A **multi-agent pipeline** that automates the creation of **YouTube Shorts** from a single topic: it generates video ideas, writes and validates scripts, produces voiceover with ElevenLabs, creates thumbnails and scene images with OpenAI, assembles the video with MoviePy, and generates SEO metadata. The workflow is orchestrated with **LangGraph** and uses **OpenAI** (GPT + image model), **ElevenLabs** (text-to-speech), **Whisper** (speech-to-text), and MoviePy (video edition).

Here's a public example of the output of the code: [Output Examples](https://www.youtube.com/@multiagent-youtube-examples).

---

## Table of Contents

- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [Configuration (APIs & Environment)](#configuration-apis--environment)
- [Configuration file (config.yaml)](#configuration-file-configyaml)
- [Running the Pipeline](#running-the-pipeline)
- [Project Overview](#project-overview)
- [Repository Structure](#repository-structure)
- [Pipeline Flow](#pipeline-flow)
- [What You Need to Change](#what-you-need-to-change)
- [Output](#output)
- [Roadmap](#roadmap)
- [Troubleshooting](#troubleshooting)

---

## Requirements

- **Python** `>= 3.12`
- **Poetry** (recommended) or another way to install dependencies from `pyproject.toml`
- **FFmpeg** (for video encoding; often required by MoviePy / imageio-ffmpeg)
- **OpenAI** API key (for GPT and image generation)
- **ElevenLabs** API key (for text-to-speech)

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/rafaelgreca/multiagent-youtube.git
cd multiagent-youtube
```

### 2. Install Poetry (if not already installed)

**Windows (PowerShell):**

```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

**macOS / Linux:**

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Ensure Poetry is on your `PATH` (see [Poetry installation](https://python-poetry.org/docs/#installation)).

### 3. Install dependencies with Poetry

From the project root:

```bash
poetry install
```

This creates a virtual environment and installs all dependencies from `pyproject.toml` (LangChain, LangGraph, OpenAI, ElevenLabs, MoviePy, Whisper, etc.).

### 4. Configure environment variables

Copy the example env file and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env` and set:

- `OPENAI_API_KEY` – your OpenAI API key
- `ELEVENLABS_API_KEY` – your ElevenLabs API key

See [Configuration](#configuration-apis--environment) for details.

### 5. Run the pipeline

```bash
poetry run python main.py
```

The pipeline will use the **topic** and options defined in `config.yaml` (see [What You Need to Change](#what-you-need-to-change)).

---

## Configuration (APIs & Environment)

All sensitive and environment-specific settings are read from the environment. The app uses `python-dotenv` and loads a `.env` file from the project root (create it from `.env.example`).

### Required environment variables

| Variable | Description | Where to get it |
|----------|-------------|------------------|
| `OPENAI_API_KEY` | OpenAI API key for GPT and image generation | [OpenAI API keys](https://platform.openai.com/api-keys) |
| `ELEVENLABS_API_KEY` | ElevenLabs API key for text-to-speech | [ElevenLabs](https://elevenlabs.io/) → Profile → API Key |

### Example `.env`

```env
OPENAI_API_KEY="sk-..."
ELEVENLABS_API_KEY="..."
```

**Important:** The code expects `ELEVENLABS_API_KEY` (not `ELEVEN_API_KEY`). Use the same name in `.env`.

### Configuration file (config.yaml)

Model and voice options are read from **`config.yaml`** at the project root. API keys stay in `.env` only; do not put secrets in the YAML file.

Edit `config.yaml` to set:

| Option | Section | Description |
|--------|---------|-------------|
| **Topic** | `topic` | The core topic of the video. |
| **Voice (speaker)** | `voice.voice_id` | ElevenLabs voice ID for the narrator. Find IDs in the [ElevenLabs Voice Library](https://elevenlabs.io/voice-library). |
| **TTS model** | `voice.model_id` | ElevenLabs TTS model (e.g. `eleven_multilingual_v2`). |
| **OpenAI text model** | `openai.text_model` | Model used for all LLM steps (ideas, script, validation, thumbnail prompt, scenes, SEO). Overrides `OPENAI_MODEL` from `.env` when set. |
| **OpenAI image model** | `openai.image_model` | Model used for thumbnail and scene image generation (e.g. `gpt-image-1-mini`). |
| **Image size** | `openai.image_size` | Image dimensions (default `1024x1536` for vertical Shorts). |
| **Image quality** | `openai.image_quality` | e.g. `medium` or `high`. |

If `config.yaml` is missing or a key is omitted, the app uses the same defaults as in the bundled `config.yaml`. For the text model, `OPENAI_MODEL` in `.env` is used as a fallback when `openai.text_model` is not set.

### Optional / behavior

- **Image model, size, quality:** Configured in `config.yaml` under `openai` (see above). Uses `OPENAI_API_KEY` from `.env`.
- **Voice:** Configured in `config.yaml` under `voice.voice_id` and `voice.model_id`.
- **Whisper:** Subtitles use OpenAI Whisper (`openai-whisper`), run locally with the `base` model; no API key needed for Whisper itself.
- **Search:** Script validation can use DuckDuckGo search (no API key) via `tools/search.py`.

---

## Running the Pipeline

1. Ensure `.env` is configured (see above).
2. (Optional) Change the **topic** in `config.yaml` (see [What You Need to Change](#what-you-need-to-change)).
3. From the project root:

   ```bash
   poetry run python main.py
   ```

4. Watch the console and `logs/` for progress. Outputs are written under `scripts/<slug>/` (script, audio, images, video, thumbnail).

---

## Project Overview

The project is a **LangGraph state machine** that:

1. **Generates ideas** – From a single topic, the LLM produces several video ideas (title + description).
2. **Writes script** – Picks one idea and writes a Shorts script (opening, development, closing).
3. **Validates script** – Another agent scores the script and can use web search for fact-checking; if the score is below a threshold, the pipeline loops back to rewrite the script.
4. **Generates voice** – Full script is sent to ElevenLabs TTS; audio is saved as MP3 and the project directory is created under `scripts/<slug>/`.
5. **Generates thumbnail** – LLM creates a thumbnail prompt; an image is generated via OpenAI and saved as `images/thumbnail.png`.
6. **Scene breakdown & images** – Script is split into scenes; for each scene an image is generated (OpenAI) and stored in state.
7. **Video assembly** – Scene images are composed with the audio (MoviePy), subtitles are added (Whisper + script fallback), and the final MP4 is written.
8. **SEO** – An SEO agent produces title, description, hashtags, keywords, hook, CTA, and a score; if the score is below threshold, SEO is regenerated until acceptable.

The shared **state** (e.g. topic, ideas, selected script, project dir, scenes, SEO) is passed between nodes; conditional edges decide whether to rewrite the script or SEO or to exit.

---

## Repository Structure

```
multiagent-youtube/
├── main.py              # Entry point: loads env, builds initial state, runs the graph
├── graph.py             # LangGraph definition: nodes and edges (idea → script → validation → voice → thumbnail → images → video → SEO)
├── state.py             # TypedDict definitions for AgentState and nested types (Idea, SelectedIdea, ValidationResult, VideoScenes, SEOMetadata)
├── settings.py          # Loads .env (API keys) and config.yaml (models, voice); exposes settings
├── config.yaml          # Voice ID, OpenAI text/image model, image size/quality (no secrets)
├── logger.py            # Loguru setup: file logs in logs/, colored console
├── .env.example         # Template for .env (copy to .env and fill API keys)
├── pyproject.toml       # Project metadata and dependencies (Poetry)
├── poetry.lock          # Locked dependency versions
│
├── agents/                    # Pipeline nodes (each updates AgentState)
│   ├── idea_agent.py          # generate_idea: topic → list of ideas (OpenAI, structured output)
│   ├── writer_agent.py        # write_script: ideas → selected_idea (title, opening, development, closing)
│   ├── critic_agent.py        # validate_script + should_rewrite_script (OpenAI + optional DuckDuckGo search)
│   ├── voice_agent.py         # generate_voice: script → ElevenLabs TTS → MP3, creates project dir and script.txt
│   ├── thumbnail_agent.py     # generate_thumbnail (prompt) + image_generation_node (OpenAI image → thumbnail.png)
│   ├── video_agent.py         # scene_breakdown_agent, scene_image_generation_node, video_assembly_agent (MoviePy, Whisper subtitles)
│   └── seo_agent.py           # generate_seo + should_rewrite_seo (OpenAI, structured SEO output)
│
├── prompts/                   # LLM prompt templates (format with topic, script, etc.)
│   ├── idea_generator.py      # Prompt used to generate random ideas about a certain topic  
│   ├── script_writer.py       # Prompt used to write the video script about the chosen idea in a short-video format
│   ├── script_validation.py   # Prompt used by the critic to validate the quality and other criterion of the script
│   ├── thumbnail_generator.py # Thumbnail generation
│   ├── video_generator.py     # Scene breakdown and scene image prompts
│   └── seo_strategist.py      # Prompt used to write hashtags, descriptions and tags about the generated video
│
├── schemas/             # Pydantic models for structured LLM outputs
│   ├── idea.py          # TopicIdea, TopicIdeas, SelectedIdea
│   ├── check.py         # QualityCheck (validation)
│   ├── image.py         # ThumbnailPrompt
│   ├── video.py         # Video (scenes)
│   └── seo.py           # SEOResult
│
├── tools/               # Callable tools used by agents
│   ├── image.py         # generate_image (OpenAI image API, base64), save_scene_images
│   └── search.py        # DuckDuckGo search tool for script validation
│
├── utils/
│   └── path_utils.py    # slug_from_title, get_project_dir (scripts/<slug>)
│
├── scripts/             # Generated output per video (created at runtime)
│   └── <slug>/          # One folder per video (title slug)
│       ├── script.txt
│       ├── <slug>.mp3
│       ├── <slug>.mp4
│       └── images/
│           ├── thumbnail.png
│           └── frames/
│               └── scene_0.png, ...
│
└── logs/                # Log files (created at runtime)
    └── multiagent-youtube_YYYY-MM-DD.log
```

---

## Pipeline Flow

```
START
  → generate_idea
  → write_script
  → validate_script
       ├─ score < 0.7 → write_script (rewrite)
       └─ score ≥ 0.7 → generate_voice
  → generate_thumbnail
  → image_generation (thumbnail image)
  → scene_breakdown_agent
  → scene_image_generation_node
  → video_assembly_agent
  → generate_seo
       ├─ seo_score < 0.7 → generate_seo (rewrite)
       └─ seo_score ≥ 0.7 → END
```

---

## What You Need to Change

### To run the code

1. **API keys**  
   Copy `.env.example` to `.env` and set:
   - `OPENAI_API_KEY`
   - `ELEVENLABS_API_KEY`

2. **Topic and initial state**  
   In `main.py`, edit the `AgentState` initial values:
   - `topic` – the theme for the Short (e.g. your current string).
   - Optionally `project_dir`, `video_output_filename`, etc., if you need different defaults.

3. **Optional: thresholds**  
   - Script rewrite: in `agents/critic.py`, `should_rewrite_script` uses `0.8`. Change the comparison if you want a different bar.
   - SEO rewrite: in `agents/seo.py`, `should_rewrite_seo` uses `0.8`. Same idea.

### To customize behavior

- **OpenAI model:** Set `openai.text_model` in `config.yaml` (e.g. `gpt-4o` for better quality, higher cost), or use `OPENAI_MODEL` in `.env` as fallback.
- **Image model/size/quality:** Set `openai.image_model`, `openai.image_size`, and `openai.image_quality` in `config.yaml`.
- **Voice:** In `config.yaml`, set `voice.voice_id` and optionally `voice.model_id` to your preferred ElevenLabs voice.
- **Prompts:** Edit files in `prompts/` to change tone, length, or structure of ideas, script, validation, thumbnail, scenes, or SEO.
- **Output directory:** `utils/path_utils.py` uses `scripts/<slug>`. Change `get_project_dir` if you want another base path.

---

## Output

After a successful run you get:

- **`scripts/<slug>/script.txt`** – Final script text.
- **`scripts/<slug>/<slug>.mp3`** – Voiceover from ElevenLabs.
- **`scripts/<slug>/images/thumbnail.png`** – Thumbnail image.
- **`scripts/<slug>/images/frames/scene_*.png`** – Per-scene images.
- **`scripts/<slug>/<slug>.mp4`** – Final Short (images + audio + subtitles).
- **State** – `result["seo"]` in code (and logged) contains title, description, hashtags, keywords, hook, CTA, score, notes.

Example:

```bash
10:30:30 | INFO     | OpenAI API key: configured
10:30:30 | INFO     | ElevenLabs API key: configured
10:30:37 | INFO     | Generated 8 ideas for topic.
10:30:41 | INFO     | Script written for idea: From Zero to Hero: The Most Unconventional Programming Learning Hacks
10:30:45 | INFO     | Validation completed. Score: 0.8. 4 issue(s).
10:30:45 | INFO     | Script saved to scripts\from_zero_to_hero_the_most_unconventional_programming_learning_hacks\script.txt
10:30:51 | INFO     | Script audio obtained successfully. Saved to scripts\from_zero_to_hero_the_most_unconventional_programming_learning_hacks\from_zero_to_hero_the_most_unconventional_programming_learning_hacks.mp3
10:30:53 | INFO     | Thumbnail prompt generated.
10:31:15 | DEBUG    | Image generated (base64 length: 2731320).
10:31:15 | INFO     | Thumbnail image generated successfully.
10:31:15 | INFO     | Thumbnail saved to scripts\from_zero_to_hero_the_most_unconventional_programming_learning_hacks\images\thumbnail.png
10:31:23 | INFO     | Found 6 scenes.
10:31:42 | DEBUG    | Image generated (base64 length: 2771868).
10:31:42 | INFO     | Scene 0 image generated successfully.
10:32:04 | DEBUG    | Image generated (base64 length: 2954784).
10:32:04 | INFO     | Scene 1 image generated successfully.
10:32:24 | DEBUG    | Image generated (base64 length: 2806652).
10:32:24 | INFO     | Scene 2 image generated successfully.
10:32:43 | DEBUG    | Image generated (base64 length: 2789548).
10:32:43 | INFO     | Scene 3 image generated successfully.
10:33:03 | DEBUG    | Image generated (base64 length: 2603296).
10:33:03 | INFO     | Scene 4 image generated successfully.
10:33:21 | DEBUG    | Image generated (base64 length: 2579856).
10:33:21 | INFO     | Scene 5 image generated successfully.
10:33:21 | INFO     | Saved 6 scene images to scripts\from_zero_to_hero_the_most_unconventional_programming_learning_hacks\images\frames.
10:33:21 | INFO     | Saved 6 scene images to disk.
10:33:30 | INFO     | Concatenating 6 clips.
10:33:38 | INFO     | Subtitles generated for 8 segments.
10:33:38 | INFO     | Adding subtitles to the video.
10:33:39 | INFO     | Saving the video to \multiagent-youtube\scripts\from_zero_to_hero_the_most_unconventional_programming_learning_hacks\from_zero_to_hero_the_most_unconventional_programming_learning_hacks.mp4.
10:41:24 | INFO     | Video assembly completed. Saved to \multiagent-youtube\scripts\from_zero_to_hero_the_most_unconventional_programming_learning_hacks\from_zero_to_hero_the_most_unconventional_programming_learning_hacks.mp4
10:41:28 | INFO     | SEO generated for video: Unconventional Hacks to Learn Programming Fast
10:41:28 | INFO     | Pipeline finished. 6 scenes.
10:41:28 | INFO     | Final SEO: {'title': 'Unconventional Hacks to Learn Programming Fast', 'description': 'Want to learn programming faster? Discover unique hacks that make coding fun and effective! From gamification to community projects, these tips will transform your learning experience. Subscribe for more programming tips!', 'hashtags': ['#ProgrammingHacks', '#LearnToCode', '#CodingTips', '#Gamification', '#TechSkills', '#YouTubeShorts'], 'keywords': ['learn programming', 'programming hacks', 'coding tips', 'gamification in coding', 'community projects for learning', 'fast programming techniques'], 'hook_line': 'Want to learn programming faster? Here are some unconventional hacks!', 'cta_line': 'Subscribe for more programming tips!', 'seo_score': 0.92, 'optimization_notes': {}}
```

---

## Roadmap
 
- [ ] Use an agent or n8n to automate the video publishing process.
- [ ] Create an agent to analyze the metrics of the previous published video. (depends on the last item)
- [ ] Use cron to create a new video every X days (or X times a week on a particular day).
- [ ] Improve subtitles.
- [X] Create a public channel and publish an example of the output so anyone can see it before using the code.
- [X] Add thumbnail at the end of the video to be easier to change the video's thumbnail on YouTube.

---

## Troubleshooting

- **Missing API key errors:** Ensure `.env` exists, has `OPENAI_API_KEY` and `ELEVENLABS_API_KEY` (and `ELEVENLABS_API_KEY` spelling), and that you run the app from the project root so `load_dotenv()` finds `.env`.
- **Poetry not found:** Install Poetry and add it to `PATH`, or use `pip install -e .` and install dependencies manually (see `pyproject.toml`).
- **FFmpeg / video errors:** Install FFmpeg and ensure it's on `PATH`; MoviePy/imageio-ffmpeg depend on it for encoding.
- **Whisper:** First run may download the `base` model; ensure you have disk space and network access.
- **Logs:** Check `logs/multiagent-youtube_YYYY-MM-DD.log` and the console for errors and which step failed.

---

## License

See [LICENSE](LICENSE) in the repository.
