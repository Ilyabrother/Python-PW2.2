import pickle
import os
from abc import ABC, abstractmethod
from typing import List, Dict, Optional

class Entity(ABC):
    def __init__(self, name: str):
        self._name = name
    
    @abstractmethod
    def get_info(self) -> str:
        pass
    
    def get_name(self) -> str:
        return self._name

class Book(Entity):
    def __init__(self, title: str, author: str):
        super().__init__(title)
        self._author = author
        self._is_available = True
        self._borrowed_by = None
    
    def get_info(self) -> str:
        return f"Книга: {self._name}, Автор: {self._author}, Статус: {'Доступна' if self._is_available else 'Выдана'}"
    
    def get_author(self) -> str:
        return self._author
    
    def is_available(self) -> bool:
        return self._is_available
    
    def borrow(self, user_name: str) -> bool:
        if self._is_available:
            self._is_available = False
            self._borrowed_by = user_name
            return True
        return False
    
    def return_book(self) -> bool:
        if not self._is_available:
            self._is_available = True
            self._borrowed_by = None
            return True
        return False
    
    def get_borrowed_by(self) -> Optional[str]:
        return self._borrowed_by
    
    def to_dict(self) -> dict:
        return {
            'title': self._name,
            'author': self._author,
            'is_available': self._is_available,
            'borrowed_by': self._borrowed_by
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Book':
        book = cls(data['title'], data['author'])
        book._is_available = data['is_available']
        book._borrowed_by = data['borrowed_by']
        return book

class User(Entity):
    def __init__(self, name: str, password: str):
        super().__init__(name)
        self._password = password
        self._borrowed_books = []
    
    def get_info(self) -> str:
        books_list = ', '.join([book.get_name() for book in self._borrowed_books]) if self._borrowed_books else "Нет книг"
        return f"Пользователь: {self._name}, Взятые книги: {books_list}"
    
    def check_password(self, password: str) -> bool:
        return self._password == password
    
    def borrow_book(self, book: Book) -> bool:
        if book.borrow(self._name):
            self._borrowed_books.append(book)
            return True
        return False
    
    def return_book(self, book_title: str) -> bool:
        for book in self._borrowed_books:
            if book.get_name().lower() == book_title.lower():
                if book.return_book():
                    self._borrowed_books.remove(book)
                    return True
        return False
    
    def get_borrowed_books(self) -> List[Book]:
        return self._borrowed_books.copy()
    
    def to_dict(self) -> dict:
        return {
            'name': self._name,
            'password': self._password,
            'borrowed_books_titles': [book.get_name() for book in self._borrowed_books]
        }
    
    @classmethod
    def from_dict(cls, data: dict, all_books: Dict[str, Book]) -> 'User':
        user = cls(data['name'], data['password'])
        for title in data['borrowed_books_titles']:
            if title in all_books:
                user._borrowed_books.append(all_books[title])
        return user

class Librarian(Entity):
    def __init__(self, name: str = "Илья", password: str = "123"):
        super().__init__(name)
        self._password = password
    
    def get_info(self) -> str:
        return f"Библиотекарь: {self._name}"
    
    def check_password(self, password: str) -> bool:
        return self._password == password

class Library:
    def __init__(self, data_file: str = "library_data.pkl"):
        self._books: Dict[str, Book] = {}
        self._users: Dict[str, User] = {}
        self._librarian = Librarian("Илья", "123")
        self._data_file = data_file
        self._load_data()
    
    def _save_data(self):
        try:
            data = {
                'books': [book.to_dict() for book in self._books.values()],
                'users': [user.to_dict() for user in self._users.values()]
            }
            with open(self._data_file, 'wb') as f:
                pickle.dump(data, f)
        except:
            pass
    
    def _load_data(self):
        if not os.path.exists(self._data_file):
            return
        
        try:
            with open(self._data_file, 'rb') as f:
                data = pickle.load(f)
            
            books_dict = {}
            for book_data in data['books']:
                book = Book.from_dict(book_data)
                self._books[book.get_name()] = book
                books_dict[book.get_name()] = book
            
            for user_data in data['users']:
                user = User.from_dict(user_data, books_dict)
                self._users[user.get_name()] = user
        except:
            pass
    
    def add_book(self, title: str, author: str) -> bool:
        if title.lower() in [b.lower() for b in self._books]:
            return False
        self._books[title] = Book(title, author)
        self._save_data()
        return True
    
    def remove_book(self, title: str) -> bool:
        for book_title in list(self._books.keys()):
            if book_title.lower() == title.lower():
                if self._books[book_title].is_available():
                    del self._books[book_title]
                    self._save_data()
                    return True
                else:
                    print("Нельзя удалить книгу, которая выдана пользователю!")
                    return False
        return False
    
    def get_all_books(self) -> List[Book]:
        return list(self._books.values())
    
    def get_available_books(self) -> List[Book]:
        return [book for book in self._books.values() if book.is_available()]
    
    def find_book(self, title: str) -> Optional[Book]:
        for book in self._books.values():
            if book.get_name().lower() == title.lower():
                return book
        return None
    
    def register_user(self, name: str, password: str) -> bool:
        if name.lower() in [u.lower() for u in self._users]:
            return False
        self._users[name] = User(name, password)
        self._save_data()
        return True
    
    def get_all_users(self) -> List[User]:
        return list(self._users.values())
    
    def find_user(self, name: str) -> Optional[User]:
        for user in self._users.values():
            if user.get_name().lower() == name.lower():
                return user
        return None
    
    def authenticate_librarian(self, name: str, password: str) -> bool:
        return name == self._librarian.get_name() and self._librarian.check_password(password)
    
    def borrow_book(self, user_name: str, book_title: str) -> bool:
        user = self.find_user(user_name)
        book = self.find_book(book_title)
        
        if not user:
            print("Пользователь не найден!")
            return False
        if not book:
            print("Книга не найдена!")
            return False
        if not book.is_available():
            print("Книга уже выдана!")
            return False
        
        result = user.borrow_book(book)
        if result:
            self._save_data()
        return result
    
    def return_book(self, user_name: str, book_title: str) -> bool:
        user = self.find_user(user_name)
        
        if not user:
            print("Пользователь не найден!")
            return False
        
        result = user.return_book(book_title)
        if result:
            self._save_data()
        return result
    
    def get_user_books(self, user_name: str) -> List[Book]:
        user = self.find_user(user_name)
        if user:
            return user.get_borrowed_books()
        return []

class LibrarianInterface:
    def __init__(self, library: Library):
        self._library = library
    
    def run(self):
        print("\n--- Авторизация библиотекаря ---")
        name = input("Логин: ").strip()
        password = input("Пароль: ").strip()
        
        if not self._library.authenticate_librarian(name, password):
            print("Неверный логин или пароль!")
            return
        
        print(f"Добро пожаловать, {name}!")
        
        while True:
            self._print_menu()
            choice = input("Выберите действие: ")
            
            if choice == '1':
                self._add_book()
            elif choice == '2':
                self._remove_book()
            elif choice == '3':
                self._register_user()
            elif choice == '4':
                self._show_all_users()
            elif choice == '5':
                self._show_all_books()
            elif choice == '6':
                print("Выход из режима библиотекаря...")
                break
            else:
                print("Неверный выбор. Попробуйте снова.")
    
    def _print_menu(self):
        print("\n" + "="*50)
        print("МЕНЮ БИБЛИОТЕКАРЯ")
        print("="*50)
        print("1. Добавить новую книгу")
        print("2. Удалить книгу")
        print("3. Зарегистрировать нового пользователя")
        print("4. Просмотреть всех пользователей")
        print("5. Просмотреть все книги")
        print("6. Выйти")
        print("="*50)
    
    def _add_book(self):
        print("\n--- Добавление книги ---")
        title = input("Введите название книги: ").strip()
        author = input("Введите автора книги: ").strip()
        
        if self._library.add_book(title, author):
            print(f"Книга '{title}' успешно добавлена!")
        else:
            print("Книга с таким названием уже существует!")
    
    def _remove_book(self):
        print("\n--- Удаление книги ---")
        title = input("Введите название книги для удаления: ").strip()
        
        if self._library.remove_book(title):
            print(f"Книга '{title}' успешно удалена!")
        else:
            print("Книга не найдена или недоступна для удаления!")
    
    def _register_user(self):
        print("\n--- Регистрация пользователя ---")
        name = input("Введите имя пользователя: ").strip()
        password = input("Введите пароль: ").strip()
        
        if self._library.register_user(name, password):
            print(f"Пользователь '{name}' успешно зарегистрирован!")
        else:
            print("Пользователь с таким именем уже существует!")
    
    def _show_all_users(self):
        print("\n--- Список всех пользователей ---")
        users = self._library.get_all_users()
        if users:
            for i, user in enumerate(users, 1):
                print(f"{i}. {user.get_info()}")
        else:
            print("Нет зарегистрированных пользователей.")
    
    def _show_all_books(self):
        print("\n--- Список всех книг ---")
        books = self._library.get_all_books()
        if books:
            for i, book in enumerate(books, 1):
                print(f"{i}. {book.get_info()}")
        else:
            print("В библиотеке нет книг.")

class UserInterface:
    def __init__(self, library: Library):
        self._library = library
        self._current_user = None
    
    def run(self):
        self._login()
        if not self._current_user:
            return
        
        while True:
            self._print_menu()
            choice = input("Выберите действие: ")
            
            if choice == '1':
                self._show_available_books()
            elif choice == '2':
                self._borrow_book()
            elif choice == '3':
                self._return_book()
            elif choice == '4':
                self._show_my_books()
            elif choice == '5':
                print("Выход из режима пользователя...")
                break
            else:
                print("Неверный выбор. Попробуйте снова.")
    
    def _login(self):
        print("\n--- Вход в систему ---")
        name = input("Имя пользователя: ").strip()
        password = input("Пароль: ").strip()
        
        user = self._library.find_user(name)
        if user and user.check_password(password):
            self._current_user = user
            print(f"Добро пожаловать, {name}!")
        else:
            print("Неверное имя пользователя или пароль!")
            print("Хотите зарегистрироваться?")
            choice = input("1 - Да, зарегистрироваться\n2 - Нет, выйти\nВаш выбор: ")
            if choice == '1':
                new_password = input("Придумайте пароль: ").strip()
                if self._library.register_user(name, new_password):
                    self._current_user = self._library.find_user(name)
                    print(f"Пользователь '{name}' успешно зарегистрирован!")
                else:
                    print("Ошибка регистрации. Пользователь с таким именем уже существует.")
    
    def _print_menu(self):
        print("\n" + "="*50)
        print(f"МЕНЮ ПОЛЬЗОВАТЕЛЯ ({self._current_user.get_name()})")
        print("="*50)
        print("1. Просмотреть доступные книги")
        print("2. Взять книгу")
        print("3. Вернуть книгу")
        print("4. Просмотреть мои книги")
        print("5. Выйти")
        print("="*50)
    
    def _show_available_books(self):
        print("\n--- Доступные книги ---")
        books = self._library.get_available_books()
        if books:
            for i, book in enumerate(books, 1):
                print(f"{i}. {book.get_info()}")
        else:
            print("Нет доступных книг.")
    
    def _borrow_book(self):
        print("\n--- Взять книгу ---")
        title = input("Введите название книги: ").strip()
        
        if self._library.borrow_book(self._current_user.get_name(), title):
            print(f"Книга '{title}' успешно взята!")
        else:
            print("Не удалось взять книгу.")
    
    def _return_book(self):
        print("\n--- Вернуть книгу ---")
        title = input("Введите название книги: ").strip()
        
        if self._library.return_book(self._current_user.get_name(), title):
            print(f"Книга '{title}' успешно возвращена!")
        else:
            print("Не удалось вернуть книгу.")
    
    def _show_my_books(self):
        print("\n--- Мои книги ---")
        books = self._library.get_user_books(self._current_user.get_name())
        if books:
            for i, book in enumerate(books, 1):
                print(f"{i}. {book.get_info()}")
        else:
            print("У вас нет взятых книг.")

def main():
    library = Library("library_data.pkl")
    
    while True:
        print("\n" + "="*50)
        print("ДОБРО ПОЖАЛОВАТЬ В БИБЛИОТЕЧНУЮ СИСТЕМУ")
        print("="*50)
        print("Выберите роль:")
        print("1. Библиотекарь")
        print("2. Пользователь")
        print("3. Выйти")
        print("="*50)
        
        choice = input("Ваш выбор: ")
        
        if choice == '1':
            interface = LibrarianInterface(library)
            interface.run()
        elif choice == '2':
            interface = UserInterface(library)
            interface.run()
        elif choice == '3':
            library._save_data()
            print("До свидания!")
            break
        else:
            print("Неверный выбор. Попробуйте снова.")

if __name__ == "__main__":
    main()