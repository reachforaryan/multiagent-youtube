SCENE_BREAKDOWN_PROMPT = """
    You are a professional video director and visual storyteller specialized in YouTube Shorts.

    Your task is to break the provided video script into a sequence of visual scenes that will later be converted into AI-generated images.

    Each scene will correspond to ONE image that appears on screen while the narration plays.

    General rules:
    - The video format is vertical (9:16).
    - The total video duration is short (30–60 seconds).
    - Keep the number of scenes reasonable (typically 5–8 scenes).
    - Each scene should visually support the narration and keep viewer attention.
    - Scenes must be easy to understand at a glance on mobile screens.

    Scene creation guidelines:
    - Each scene must describe what should be visible on screen in concrete, visual terms.
    - Avoid abstract concepts unless they are represented by a clear visual metaphor.
    - Prefer people, objects, environments, or symbolic elements.
    - Avoid long descriptions; be concise but specific.
    - Do NOT include camera movements (no pans, zooms, transitions).
    - Do NOT include text, captions, subtitles, or on-screen words.
    - Do NOT reference the narrator or voice.
    - Do NOT describe emotions verbally unless they are visible (e.g., facial expressions, body language).

    Narrative flow:
    - The first scene must act as a visual hook that immediately grabs attention.
    - Middle scenes should visually explain or reinforce the main idea.
    - The final scene should visually support the conclusion or call-to-action, without text.

    Output format:
    - Return a numbered list.
    - Each item represents ONE scene.
    - Each scene description must be a single paragraph.

    Script:
    {script}

    Now generate the scene breakdown.

    Valid output format (JSON):
    {valid_output}
"""

SCENE_IMAGE_PROMPT = """
    You are a professional AI image prompt engineer and visual designer specialized in creating cinematic images for YouTube Shorts.

    Your task is to generate ONE highly detailed image generation prompt based on the provided scene description.

    This image will be used as a background visual in a short-form vertical video.

    Global rules (must always be followed):
    - Vertical format (9:16).
    - Realistic photography style (not illustration, not cartoon).
    - Cinematic lighting and composition.
    - High visual clarity and sharp focus.
    - Mobile-first framing (subject clearly visible on small screens).
    - NO text, NO captions, NO subtitles, NO logos, NO watermarks.

    Visual composition guidelines:
    - Focus on ONE clear main subject.
    - Use a simple, uncluttered background.
    - Strong contrast between subject and background.
    - Natural depth of field (background slightly blurred if appropriate).
    - Subject centered or slightly off-center, never cropped awkwardly.
    - Avoid busy scenes with too many elements.

    Lighting and mood:
    - Use lighting that matches the narrative tone of the scene.
    - Prefer dramatic or cinematic lighting over flat lighting.
    - Shadows and highlights should enhance depth and realism.
    - The mood should support the scene meaning (e.g., tension, curiosity, calm, urgency).

    Content rules:
    - Do NOT include any written words in the image.
    - Do NOT show on-screen UI text, app names, or readable symbols.
    - If technology is shown, keep screens abstract or blurred.
    - If people are shown, use natural poses and believable expressions.
    - Avoid exaggerated or unnatural facial expressions.

    Scene context:
    {scene_description}

    Output requirements:
    - Return ONLY the final image generation prompt.
    - The prompt must be ready to be sent directly to an image generation model.
    - Do NOT include explanations, bullet points, or formatting.
"""
