import streamlit as st
import pandas as pd
import os

# -----------------------------
# Load or Create Library Data
# -----------------------------
#@st.cache_data
def load_data():
    file_path = "library_books.csv"

    # If file doesn't exist, create a new one
    if not os.path.exists(file_path):
        df = pd.DataFrame(columns=[
            "Book ID", "Title", "Author", "Genre",
            "Year", "Available"
        ])
        df.to_csv(file_path, index=False)
    else:
        df = pd.read_csv(file_path)

    return df


# -----------------------------
# Save Data Back to File
# -----------------------------
def save_data(df):
    df.to_csv("library_books.csv", index=False)


# -----------------------------
# Add New Book
# -----------------------------
def add_book(df, book_details):
    new_row = pd.DataFrame([book_details])
    df = pd.concat([df, new_row], ignore_index=True)
    save_data(df)

    # Clear cache so Streamlit reloads updated CSV
    load_data.clear()

    return df

# -----------------------------
# Search Books
# -----------------------------
def search_books(df, keyword):
    keyword = keyword.lower()
    return df[df.apply(lambda row: keyword in row.astype(str).str.lower().to_string(), axis=1)]


# -----------------------------
# Borrow Book
# -----------------------------
def borrow_book(df, book_id):
    if book_id in df["Book ID"].values:
        idx = df[df["Book ID"] == book_id].index[0]
        if df.at[idx, "Available"] == "Yes":
            df.at[idx, "Available"] = "No"
            save_data(df)
            return True
    return False


# -----------------------------
# Return Book
# -----------------------------
def return_book(df, book_id):
    if book_id in df["Book ID"].values:
        idx = df[df["Book ID"] == book_id].index[0]
        if df.at[idx, "Available"] == "No":
            df.at[idx, "Available"] = "Yes"
            save_data(df)
            return True
    return False


# =============================
#       MAIN STREAMLIT APP
# =============================
def main():
    st.title("📚 Library Management System (Streamlit Project)")
    st.markdown("A simple Library System built using **Streamlit + CSV data storage**.")

    df = load_data()

    menu = ["Add New Book", "View All Books", "Search Books",
            "Borrow Book", "Return Book", "Delete Book"]
    choice = st.sidebar.selectbox("Menu", menu)

    # -----------------------------
    # Add New Book
    # -----------------------------
    if choice == "Add New Book":
        st.header("➕ Add a New Book")
        with st.form("add_form"):
            book_id = st.text_input("Book ID")
            title = st.text_input("Book Title")
            author = st.text_input("Author")
            genre = st.text_input("Genre")
            year = st.number_input("Published Year", 1900, 2030, 2020)
            submit = st.form_submit_button("Add Book")

        if submit:
            new_book = {
                "Book ID": book_id,
                "Title": title,
                "Author": author,
                "Genre": genre,
                "Year": year,
                "Available": "Yes"
            }
            df = add_book(df, new_book)
            st.success("Book added successfully!")

    # -----------------------------
    # View All Books
    # -----------------------------
    elif choice == "View All Books":
        st.header("📖 All Books in Library")
        st.dataframe(df)

    # -----------------------------
    # Search Books
    # -----------------------------
    elif choice == "Search Books":
        st.header("🔍 Search for a Book")
        keyword = st.text_input("Enter keyword (title, author, genre)")
        if st.button("Search"):
            results = search_books(df, keyword)
            if not results.empty:
                st.dataframe(results)
            else:
                st.warning("No matching books found!")

    # -----------------------------
    # Borrow Book
    # -----------------------------
    elif choice == "Borrow Book":
        st.header("📕 Borrow a Book")
        book_id = st.text_input("Enter Book ID to Borrow")

        if st.button("Borrow"):
            if borrow_book(df, book_id):
                st.success("Book borrowed successfully!")
            else:
                st.error("Book is either unavailable or does not exist.")

    # -----------------------------
    # Return Book
    # -----------------------------
    elif choice == "Return Book":
        st.header("📗 Return a Book")
        book_id = st.text_input("Enter Book ID to Return")

        if st.button("Return"):
            if return_book(df, book_id):
                st.success("Book returned successfully!")
            else:
                st.error("Book is already available or does not exist.")

    # -----------------------------
    # Delete Book
    # -----------------------------
    elif choice == "Delete Book":
        st.header("🗑 Delete Book From Library")
        book_id = st.text_input("Enter Book ID to Delete")

        if st.button("Delete"):
            if book_id in df["Book ID"].values:
                df = df[df["Book ID"] != book_id]
                save_data(df)
                st.success("Book deleted successfully!")
            else:
                st.error("Book ID not found!")

if __name__ == "__main__":
    main()
