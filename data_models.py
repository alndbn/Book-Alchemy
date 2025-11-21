from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Author(db.Model):
    __tablename__ = 'authors'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    birth_date = db.Column(db.Date)
    date_of_death = db.Column(db.Date, nullable=True)

    books = db.relationship('Book', backref='author', lazy='dynamic')

    def __repr__(self):
        return f"<Author id={self.id}, name='{self.name}'>"

    def __str__(self):
        birth = self.birth_date.strftime('%Y-%m-%d') if self.birth_date else 'N/A'
        death = self.date_of_death.strftime('%Y-%m-%d') if self.date_of_death else 'N/A'
        return f"Author: {self.name} (birth date: {birth}, date of death: {death})"



class Book(db.Model):
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(13), unique=True, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    publication_year = db.Column(db.Integer)

    author_id = db.Column(db.Integer, db.ForeignKey('authors.id'), nullable=False)

    def __repr__(self):
        return f"<Book id={self.id}, title='{self.title}', author_id={self.author_id}>"

    def __str__(self):
        author_name = self.author.name if self.author else 'Unknown Autor'
        return f"Book: '{self.title}' ({self.publication_year}) from {author_name}"


