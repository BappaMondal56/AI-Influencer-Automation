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
import gc


def extract_frames_memory(video_path, interval=1.5, max_frames=6):
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    
    cap.set(cv2.CAP_PROP_POS_MSEC, 1000)
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    if fps <= 0:
        fps = 24  # fallback
    
    frame_interval = int(fps * interval)
    frames = []
    frame_count = 0
    saved = 0

    while True:
        ret, frame = cap.read()
        if not ret or saved >= max_frames:
            break

        if frame_count % frame_interval == 0:
            # Reduce resolution to lower memory pressure on ollama
            frame = cv2.resize(frame, (336, 336))  # smaller than 448x448
            success, buffer = cv2.imencode(
                ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75]  # compress more
            )
            if success:
                frames.append(buffer.tobytes())
                saved += 1
            
            del frame  # explicitly free frame memory

        frame_count += 1

    cap.release()
    return frames


def generate_caption(media_path):
    ext = os.path.splitext(media_path)[1].lower()

    image_ext = [".jpg", ".jpeg", ".png", ".webp"]
    video_ext = [".mp4", ".mov", ".avi", ".mkv"]

    if ext in image_ext:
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
        frames = extract_frames_memory(media_path)
        
        if not frames:
            raise ValueError("No frames extracted from video")
        
        print(f"Extracted {len(frames)} frames, sending to model...")

        try:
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
        finally:
            # Always free frames from memory after the call
            del frames
            gc.collect()

    else:
        raise ValueError("Unsupported file type")

    return response["message"]["content"].strip()