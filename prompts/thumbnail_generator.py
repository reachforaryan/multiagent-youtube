THUMBAIL_PROMPT_GENERATOR = """
    You are a professional YouTube thumbnail designer specialized in high click-through-rate (CTR) thumbnails.

    Your task is to generate a single thumbnail image for a YouTube video.

    The thumbnail must include:
    1) A visually strong background image that clearly represents the video topic.
    2) A short, bold title written directly on the image.

    Guidelines for the background:
    - The background must be directly related to the video topic and script description.
    - Use a realistic, cinematic photography style.
    - Strong contrast, dramatic lighting, and clear focal point.
    - Avoid cluttered or noisy backgrounds.
    - The background must support the title, not compete with it.

    Guidelines for the title text:
    - The title must be SHORT (maximum 3–5 words).
    - The text must be bold, high-contrast, and easy to read on mobile.
    - Use large typography with clear separation from the background.
    - Place the text in a clean area with enough negative space.
    - The text should spark curiosity or urgency.
    - Do NOT use subtitles or long sentences.

    Composition rules:
    - Vertical format (9:16).
    - Subject centered or slightly off-center.
    - Leave visual space specifically for the title text.
    - Mobile-first composition.

    Styling:
    - Realistic photography
    - Cinematic lighting
    - Shallow depth of field
    - High sharpness
    - Social-media optimized contrast and saturation

    Context:
    - Video topic: {video_topic}
    - Video title text to include: {video_title}
    - Video description/summary: {script}
    - Emotion to trigger: curiosity, surprise, intrigue, urgency

    Output rules:
    - Generate ONE single image.
    - Include the title text directly on the image.
    - No logos, no watermarks, no branding.
    - The result must look like a real YouTube Shorts thumbnail.


    Valid output format (JSON):
        {valid_output}
"""
