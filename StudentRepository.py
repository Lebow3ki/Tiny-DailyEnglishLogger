import sqlite3
from dataclasses import dataclass
from typing import Optional
from datetime import datetime as _dt
import db

def parse_created_at(value):
    if value is None:
        return None
    if isinstance(value, _dt):
        return value
    if isinstance(value, str):
        try:
            return _dt.fromisoformat(value)
        except ValueError:
            try:
                return _dt.strptime(value, '%d.%m.%Y:%M:%S%z')
            except ValueError:
                return None
    return None
def row_to_user(row):
    return Student(
    id = row['id'],
    first_name = row['first_name'],
    last_name = row['last_name'],
    email = row['email'],
    age = row['age'],
    group_id=row['group_id'],
    created_at = parse_created_at(row['created_at'])
    )
def _user_to_insert_params(s: "Student") -> tuple:
    return (s.first_name, s.last_name, s.email, s.age, s.group_id)
def _student_to_update_params(s: "Student") -> tuple:
    return (s.first_name, s.last_name, s.email, s.age, s.group_id, s.id)
@dataclass
class Student:
    id: Optional[int]
    first_name: str
    last_name: str
    email: str
    age: Optional[int] = None
    group_id: Optional[int] = None
    created_at: Optional[_dt] = None
class StudentRepository:
    def __init__(self):
        pass
    def create_table(self):
        create_groups_table = """
            CREATE TABLE IF NOT EXISTS groups(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
                );
            """
        create_students_table = """
            CREATE TABLE IF NOT EXISTS students(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT UNIQUE,
                age INTEGER,
                group_id INTEGER REFERENCES groups(id) ON DELETE SET NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """
        create_index = """
        CREATE INDEX IF NOT EXISTS idx_students_group_id ON students(group_id);
        """
        with db.get_connection() as conn:
            cur = conn.cursor()
            cur.execute(create_groups_table)
            cur.execute(create_students_table)
            cur.execute(create_index)
    def get_by_email(self, email: str) -> Student | None:
        email = email.lower().strip()
        try:
            with db.get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cur = conn.execute(
                    "SELECT id, first_name, last_name, email, age, group_id, created_at"  
                    "FROM students WHERE email = ? LIMIT 1;",
                    (email,),
                )
                row = cur.fetchone()
                return row if row else None
        except sqlite3.Error as e:
            print(f'Ошибка базы данных: {e}')

    def _student_to_insert_params(s: "Student") -> tuple:
        return (s.first_name, s.last_name, s.email, s.age, s.group_id)
    def _student_to_update_params(s: "Student") -> tuple:
        return (s.first_name, s.last_name, s.email, s.age, s.group_id, s.id)
    def add_student(self, s: Student) -> Student | None:
        with db.get_connection() as conn:
            cur = conn.cursor()
            st = _student_to_insert_params(s)
            cur.execute(
                "INSERT INTO students(id, first_name, last_name, email, age, group_id, created_at)"
                "VALUES(st['first_name'], st['last_name'], st['email'], st['age'], st['group_id']")
            )