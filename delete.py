import os
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

if not url or not key:
    raise Exception("Supabase URL or Key not found!")

sb: Client = create_client(url, key)

# --- DELETE FUNCTIONS ---
def delete_member(member_id):
    """Delete a member if no borrowed books"""
    # Check borrow records
    borrowed = sb.table("borrow_records").select("*").eq("member_id", member_id).execute()
    if borrowed.data:
        return {"error": " Cannot delete. Member has borrowed books."}

    resp = sb.table("members").delete().eq("member_id", member_id).execute()
    return resp.data

def delete_book(book_id: int):
    borrowed = sb.table("borrow_records") \
        .select("record_id") \
        .eq("book_id", book_id) \
        .is_("return_date", "null") \
        .execute()

    if borrowed.data:
        print("Cannot delete book — it is currently borrowed.")
        return None

    resp = sb.table("books").delete().eq("book_id", book_id).execute()
    print("Book deleted.")
    return resp.data

# --- Interactive Menu ---
if __name__ == "__main__":
    print("Delete Menu:")
    print("1. Delete Member")
    print("2. Delete Book")

    choice = input("Enter choice (1/2): ").strip()

    if choice == "1":
        member_id = int(input("Enter Member ID: ").strip())
        result = delete_member(member_id)
        print("Result:", result)

    elif choice == "2":
        book_id = int(input("Enter Book ID: ").strip())
        result = delete_book(book_id)
        print("Result:", result)

    else:
        print(" Invalid choice")
