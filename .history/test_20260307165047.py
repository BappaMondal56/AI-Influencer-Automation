from db.ai_creator_queries import get_active_ai_creators
creators = get_active_ai_creators()
print("Creators found:", [creator["user_id"] for creator in creators])