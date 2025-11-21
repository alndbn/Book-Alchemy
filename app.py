from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import date
import os
from data_models import db, Author, Book

app = Flask(__name__)


basedir = os.path.abspath(os.path.dirname(__file__))
#db_path = os.path.join(basedir, 'data', 'library.sqlite')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"

db.init_app(app)


@app.route("/", methods=["GET"])
def home():
    search_term = request.args.get("search", "").strip()
    sort = request.args.get("sort", "title")
    message = request.args.get("message")

    query = Book.query.join(Author)

    if search_term:
        query = query.filter(Book.title.ilike(f"%{search_term}%"))

    if sort == "author":
        query = query.order_by(Author.name.asc())
    else:
        query = query.order_by(Book.title.asc())

    books = query.all()
    no_results = bool(search_term) and len(books) == 0

    return render_template(
        "home.html",
        books=books,
        search_term=search_term,
        no_results=no_results,
        message=message
    )


def setup_database():
    with app.app_context():
        db.create_all()
        print("Database-Tabel (authors und books) successfully created.")


@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    success_message = None
    error_message = None

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        birth_date_str = request.form.get('birth_date')
        death_date_str = request.form.get('date_of_death')

        existing_author = Author.query.filter_by(name=name).first()
        if existing_author:
            error_message = f"The author '{name}' already exists."
        else:
            birth_date = date.fromisoformat(birth_date_str) if birth_date_str else None
            date_of_death = date.fromisoformat(death_date_str) if death_date_str else None

            new_author = Author(
                name=name,
                birth_date=birth_date,
                date_of_death=date_of_death
            )

            db.session.add(new_author)
            db.session.commit()

            success_message = f"Author '{name}' successfully added!"

    return render_template(
        'add_author.html',
        success_message=success_message,
        error_message=error_message
    )



@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    success_message = None
    authors = Author.query.order_by(Author.name).all()

    if request.method == 'POST':
        title = request.form.get('title')
        isbn = request.form.get('isbn')
        publication_year_str = request.form.get('publication_year')
        author_id = request.form.get('author_id')

        publication_year = int(publication_year_str) if publication_year_str else None

        new_book = Book(
            title=title,
            isbn=isbn,
            publication_year=publication_year,
            author_id=author_id
        )

        db.session.add(new_book)
        db.session.commit()

        success_message = f"Book '{title}' added successfully!"

    return render_template('add_book.html', authors=authors, success_message=success_message)


@app.route("/book/<int:book_id>/delete", methods=["POST"])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    author = book.author

    db.session.delete(book)

    remaining_books = Book.query.filter_by(author_id=author.id).count() - 1

    if remaining_books <= 0:
        db.session.delete(author)
        message = f"Book '{book.title}' and author '{author.name}' deleted successfully."
    else:
        message = f"Book '{book.title}' deleted successfully."

    db.session.commit()

    return redirect(url_for("home", message=message))



if __name__ == '__main__':
    #if not os.path.exists(db_path):
    setup_database()
    app.run(debug=True)
