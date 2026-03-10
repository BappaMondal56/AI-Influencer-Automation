from unittest import result
import pymysql

from db.database import get_connection


# -----------------------------
# Insert Scheduled Post
# -----------------------------
def insert_scheduled_post(ai_creator_id, caption, theme, media_url, scheduled_time):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO ai_posts
    (
        ai_creator_id,
        caption,
        theme,
        media_url,
        scheduled_time,
        status
    )
    VALUES (%s,%s,%s,%s,%s,'scheduled')
    """

    cursor.execute(query, (
        ai_creator_id,
        caption,
        theme,
        media_url,
        scheduled_time
    ))

    conn.commit()

    post_id = cursor.lastrowid
 
    cursor.close()
    conn.close()

    return post_id


# -----------------------------
# Count posts today
# -----------------------------
def count_posts_today(ai_creator_id):

    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT COUNT(*) as count
    FROM ai_posts
    WHERE ai_creator_id = %s
    AND DATE(scheduled_time) = CURDATE()
    AND status IN ('scheduled','processing','posted')
    """

    cursor.execute(query, (ai_creator_id,))

    result = cursor.fetchone()
    count = result["count"]

    cursor.close()
    conn.close()

    return count


# -----------------------------
# Lock post for processing
# -----------------------------
def mark_processing(post_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE ai_posts
    SET status = 'processing'
    WHERE id = %s AND status = 'scheduled'
    """

    cursor.execute(query, (post_id,))
    conn.commit()

    rows = cursor.rowcount

    cursor.close()
    conn.close()

    return rows


def get_used_media(ai_creator_id):

    conn = get_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
    SELECT media_url
    FROM ai_posts
    WHERE ai_creator_id = %s
    """

    cursor.execute(query, (ai_creator_id,))

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [r["media_url"] for r in rows]


# -----------------------------
# Mark post as posted
# -----------------------------
def mark_posted(post_id, platform_post_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE ai_posts
    SET
        status = 'posted',
        posted_at = NOW(),
        platform_post_id = %s
    WHERE id = %s
    """

    cursor.execute(query, (
        platform_post_id,
        post_id
    ))

    conn.commit()

    cursor.close()
    conn.close()



