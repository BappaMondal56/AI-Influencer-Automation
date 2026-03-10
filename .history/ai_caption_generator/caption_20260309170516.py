# import ollama
# def generate_caption(image_path):
#     response = ollama.chat(
#         model='qwen2.5vl:3b',   # best for your setup
#         messages=[{
#             'role': 'user',
#             'content': """
#     Generate a catchy, human Instagram/TikTok caption.
#     Make it fun, emotional, add emojis and 3-5 viral hashtags.
#     Max 2 sentences.
#     """,
#             'images': [image_path]
#         }]
#     )

#     caption = response['message']['content']
#     return caption.strip()
import ollama
import os
import cv2


def extract_frames_memory(video_path, interval=1.5, max_frames=6):
    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_POS_MSEC, 1000)  # skip first second
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps * interval)

    frames = []
    frame_count = 0
    saved = 0

    while True:
        ret, frame = cap.read()
        if not ret or saved >= max_frames:
            break

        if frame_count % frame_interval == 0:
            # encode frame to JPEG in memory
            frame = cv2.resize(frame, (448, 448))
            success, buffer = cv2.imencode(".jpg", frame)
            if success:
                frames.append(buffer.tobytes())
                saved += 1

        frame_count += 1

    cap.release()
    return frames


def generate_caption(media_path):

    ext = os.path.splitext(media_path)[1].lower()

    image_ext = [".jpg", ".jpeg", ".png", ".webp"]
    video_ext = [".mp4", ".mov", ".avi", ".mkv"]

    if ext in image_ext:

        # IMAGE
        response = ollama.chat(
            model="qwen2.5vl:3b",
            messages=[{
                "role": "user",
                "content": """
Generate a catchy, human Instagram/TikTok caption.
Make it fun, emotional, add emojis and 3-5 viral hashtags.
Max 2 sentences.
""",
                "images": [media_path]
            }]
        )

    elif ext in video_ext:

        # VIDEO
        frames = extract_frames_memory(media_path)

        response = ollama.chat(
            model="qwen2.5vl:3b",
            messages=[{
                "role": "user",
                "content": """
These images are frames extracted from the same video.

First understand the main action happening across the frames.

Then write a viral Instagram/TikTok caption about that action.

Rules:
- mention the action in the caption
- 1–2 sentences
- include emojis
- include 3–5 hashtags
""",
                "images": frames
            }]
        )

    else:
        raise ValueError("Unsupported file type")

    return response["message"]["content"].strip()


