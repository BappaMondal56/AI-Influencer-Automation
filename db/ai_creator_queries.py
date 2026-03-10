import uuid
import json
from db.database import get_connection
import pymysql


def insert_ai_creator(data, user_data):

    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    ai_id = str(uuid.uuid4())

    query = """
    INSERT INTO ai_creators(
        id,
        user_id,
        name,
        username,
        bio,
        email,
        password,
        gender,
        ethnicity,
        eye_color,
        skin_tone,
        hair_style,
        hair_color,
        body_type,
        age,
        breast_size,
        butt_size,
        niche,
        tone,
        posting_frequency,
        active_hours,
        avatar_style,
        content_themes,
        personality_prompt,
        is_active,
        created_by_admin
    )
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    cursor.execute(query, (

        ai_id,
        user_data["id"],
        user_data["name"],
        user_data["username"],
        user_data["bio"],
        
        data.email,
        data.password,
        data.gender,
        data.ethnicity,
        data.eye_color,
        data.skin_tone,
        data.hair_style,
        data.hair_color,
        data.body_type,
        data.age,
        data.breast_size,
        data.butt_size,

        data.niche,
        data.tone,

        json.dumps(data.posting_frequency),
        json.dumps(data.active_hours),

        data.avatar_style,
        json.dumps(data.content_themes),

        data.personality_prompt,
        data.is_active,
        data.created_by_admin
    ))

    conn.commit()
    cursor.close()
    conn.close()

    return ai_id


# ------------------------------
# Get Active AI Creators
# ------------------------------

def get_active_ai_creators():

    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT *
    FROM ai_creators
    WHERE is_active = 1
    """

    cursor.execute(query)

    creators = cursor.fetchall()

    cursor.close()
    conn.close()

    # convert JSON fields back to python
    for creator in creators:

        if creator["posting_frequency"]:
            creator["posting_frequency"] = json.loads(creator["posting_frequency"])

        if creator["active_hours"]:
            creator["active_hours"] = json.loads(creator["active_hours"])

        if creator["content_themes"]:
            creator["content_themes"] = json.loads(creator["content_themes"])

    return creators



def get_ai_creator_by_id(ai_creator_id):

    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT *
    FROM ai_creators
    WHERE id = %s
    """

    cursor.execute(query, (ai_creator_id,))

    creator = cursor.fetchone()

    cursor.close()
    conn.close()

    return creator