import requests
from config import API_POST_URL
TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzZXRSZWZyZXNoVFRMIjoiNDMyMDAiLCJpc3MiOiJodHRwczovL2JldGEtYWRtaW4uZmxpcXp3b3JsZC5jb20vYXBpL2xvZ2luIiwiaWF0IjoxNzcyODYzNTA2LCJleHAiOjE3NzU0NTU1MDYsIm5iZiI6MTc3Mjg2MzUwNiwianRpIjoicmEzR2lLOU81Y3NhSVNsOCIsInN1YiI6IjE1MSIsInBydiI6Ijg3ZTBhZjFlZjlmZDE1ODEyZmRlYzk3MTUzYTE0ZTBiMDQ3NTQ2YWEifQ.PYeoLteDvm_VgvaxcrwPgVsdhUuuhj1_yF92cu5Ee0I"

image_path = "data/media/videos/post2.mp4"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json"
}

data = {
    "access_type": "public",
    "post_with_story": "off",
    "text": "This is an automated AI influencer post (video) 🤖🔥",
    "price": 1,
    "release_date": "",
    "expire_date": ""
}

files = {
    "attachments[0]": open(image_path, "rb") 
}

res = requests.post(API_POST_URL, headers=headers, data=data, files=files)

print(res.status_code)
print(res.text)