import requests

API_URL = "https://admin.fliqzworld.com/api/post/add"
TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzZXRSZWZyZXNoVFRMIjoiNDMyMDAiLCJpc3MiOiJodHRwczovL2FkbWluLmZsaXF6d29ybGQuY29tL2FwaS9sb2dpbiIsImlhdCI6MTc3MTU2ODUxNSwiZXhwIjoxNzc0MTYwNTE1LCJuYmYiOjE3NzE1Njg1MTUsImp0aSI6IlQyc3VwNjRWdkV2Vm5YRGQiLCJzdWIiOiIyNyIsInBydiI6Ijg3ZTBhZjFlZjlmZDE1ODEyZmRlYzk3MTUzYTE0ZTBiMDQ3NTQ2YWEifQ.S2m0KxC6qq_u18WIYyJypC0rOBKFv0Ln9YkmN67UJyA"

image_path = "data/videos/post2.png"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json"
}

data = {
    "access_type": "public",
    "post_with_story": "on",
    "text": "This is an automated AI influencer post and story 🤖🔥",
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