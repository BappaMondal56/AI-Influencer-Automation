# from db.ai_creator_queries import get_active_ai_creators
# creators = get_active_ai_creators()
# print("Creators found:", [creator["user_id"] for creator in creators])
# import os

# creators = [151, 148, 152]

# base_path = "data/media"

# for creator_id in creators:
#     images_path = os.path.join(base_path, str(creator_id), "images")
#     videos_path = os.path.join(base_path, str(creator_id), "videos")

#     os.makedirs(images_path, exist_ok=True)
#     os.makedirs(videos_path, exist_ok=True)

# print("Folders created successfully!")

import os
import sys


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)
from ai_caption_generator.caption import generate_caption
caption = generate_caption("data/media/151/images/post3.jpeg")
print("Generated caption:", caption)