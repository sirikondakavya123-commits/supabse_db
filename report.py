import os
from supabase import create_client, Client
from dotenv import load_dotenv
from datetime import datetime, timedelta
from collections import Counter

# Load Supabase
load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")
sb: Client = create_client(url, key)

# 1. Top 5 most borrowed books
def top_5_books():
    resp = sb.table("borrow_records").select("books(title)").execute()
    titles = [r["books"]["title"] for r in resp.data]
    return Counter(titles).most_common(5)

# 2. Members with overdue books (>14 days)
def overdue_members():
    cutoff = (datetime.utcnow() - timedelta(days=14)).isoformat()
    resp = (
        sb.table("borrow_records")
        .select("members(name,email), books(title), borrow_date")
        .is_("return_date", "null")        # Must be "null" as string
        .lt("borrow_date", cutoff)         # Borrowed before cutoff
        .execute()
    )
    return resp.data

# 3. Total books borrowed per member
def books_per_member():
    resp = sb.table("borrow_records").select("members(name)").execute()
    names = [r["members"]["name"] for r in resp.data]
    return Counter(names).most_common()

# --------- Main ---------
if __name__ == "__main__":
    print("Top 5 Books:", top_5_books())
    print("Overdue Members:", overdue_members())
    print("Books Per Member:", books_per_member())
