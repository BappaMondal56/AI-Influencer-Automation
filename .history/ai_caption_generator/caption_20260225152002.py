import ollama
def generate_caption(image_path):
    response = ollama.chat(
        model='qwen2.5vl:3b',   # best for your setup
        messages=[{
            'role': 'user',
            'content': """
    Generate a catchy, human Instagram/TikTok caption.
    Make it fun, emotional, add emojis and 3-5 viral hashtags.
    Max 2 sentences.
    """,
            'images': [image_path]
        }]
    )

    caption = response['message']['content']
    return caption.strip()