def sync_user_stats(users, reviews, user_ids):
    ids = [uid for uid in set(user_ids) if uid is not None]
    if not ids:
        return
    review_counts = reviews.count_reviews_by_users(ids)
    comment_counts = reviews.count_comments_by_users(ids)
    for uid in ids:
        users.set_stats(
            uid,
            review_counts.get(uid, 0),
            comment_counts.get(uid, 0),
        )
