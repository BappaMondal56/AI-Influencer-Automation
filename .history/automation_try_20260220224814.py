import requests

API_URL = "https://admin.fliqzworld.com/api/post/add"
TOKEN = "PASTE_YOUR_BEARER_TOKEN"

image_path = "images/post1.jpg"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json"
}

data = {
    "access_type": "public",
    "post_with_story": "off",
    "text": "This is an automated AI influencer post 🤖🔥",
    "price": 0,
    "release_date": "",
    "expire_date": ""
}

files = {
    "attachments[0]": open(image_path, "rb") 
}

res = requests.post(API_URL, headers=headers, data=data, files=files)

print(res.status_code)
print(res.text)