from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

teacher_student_association = Table(
    'teacher_student_association',
    Base.metadata,
    Column('teacher_id', Integer, ForeignKey('users.id')),
    Column('student_id', Integer, ForeignKey('users.id'))
)


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    user_type = Column(String(20), default='student')  # student/teacher/parent
    role = Column(String(20), default='schoolboy')  # schoolboy/student/teacher
    grade = Column(String(10))  # 10A, 11B, etc.
    group_name = Column(String(50))  # для студентов - название группы
    class_name = Column(String(50))  # для школьников - название класса
    created_at = Column(DateTime, default=datetime.utcnow)

    # Связи для учителя
    students = relationship(
        "User",
        secondary=teacher_student_association,
        primaryjoin=id == teacher_student_association.c.teacher_id,
        secondaryjoin=id == teacher_student_association.c.student_id,
        backref="teachers"
    )


class Schedule(Base):
    __tablename__ = 'schedules'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    day_of_week = Column(String(10))  # monday, tuesday, etc.
    lesson_number = Column(Integer)  # 1, 2, 3, ...
    subject = Column(String(100))
    classroom = Column(String(20))
    start_time = Column(String(5))  # 08:30
    end_time = Column(String(5))  # 09:15
    teacher = Column(String(100))
    is_permanent = Column(Boolean, default=True)
    is_common = Column(Boolean, default=False)  # общее расписание для класса
    class_name = Column(String(50))  # для общего расписания
    valid_from = Column(DateTime)
    valid_to = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class TemporaryChange(Base):
    __tablename__ = 'temporary_changes'

    id = Column(Integer, primary_key=True)
    schedule_id = Column(Integer, ForeignKey('schedules.id'))
    change_date = Column(DateTime)
    new_subject = Column(String(100))
    new_classroom = Column(String(20))
    new_teacher = Column(String(100))
    reason = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)

class Homework(Base):
    __tablename__ = 'homeworks'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    subject_id = Column(Integer, ForeignKey('subjects.id'))
    description = Column(Text)
    due_date = Column(DateTime)
    priority = Column(Integer, default=1)  # 1-3 scale
    is_completed = Column(Boolean, default=False)
    estimated_duration = Column(Integer)  # in minutes
    created_at = Column(DateTime, default=datetime.utcnow)

class Subject(Base):
    __tablename__ = 'subjects'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    difficulty_level = Column(Integer, default=3)  # 1-5 scale
    description = Column(Text)


class CalendarEvent(Base):
    __tablename__ = 'calendar_events'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    title = Column(String(200))
    description = Column(Text)
    event_date = Column(DateTime)
    end_date = Column(DateTime)
    event_type = Column(String(50))  # homework, test, holiday, etc.
    subject = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
# from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Float
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.sql import func
# from datetime import datetime
#
# Base = declarative_base()
#
# class User(Base):
#     __tablename__ = 'users'
#
#     id = Column(Integer, primary_key=True)
#     telegram_id = Column(Integer, unique=True, nullable=False)
#     username = Column(String(100))
#     first_name = Column(String(100))
#     last_name = Column(String(100))
#     user_type = Column(String(20), default='student')  # Только student
#     grade = Column(String(10))  # 5 класс, 10 класс, 1 курс и т.д.
#     created_at = Column(DateTime, default=datetime.utcnow)
#     notification_enabled = Column(Boolean, default=True)
#
# class Subject(Base):
#     __tablename__ = 'subjects'
#
#     id = Column(Integer, primary_key=True)
#     name = Column(String(100), unique=True, nullable=False)
#     difficulty_level = Column(Integer, default=3)  # 1-5 scale
#     description = Column(Text)
#
# class Schedule(Base):
#     __tablename__ = 'schedules'
#
#     id = Column(Integer, primary_key=True)
#     user_id = Column(Integer, ForeignKey('users.id'))
#     day_of_week = Column(String(10))  # monday, tuesday, etc.
#     lesson_number = Column(Integer)
#     subject_id = Column(Integer, ForeignKey('subjects.id'))
#     classroom = Column(String(20))
#     start_time = Column(String(5))  # 08:30
#     end_time = Column(String(5))    # 09:15
#     teacher = Column(String(100))
#     is_permanent = Column(Boolean, default=True)
#     created_at = Column(DateTime, default=datetime.utcnow)
#
# class TemporaryChange(Base):
#     __tablename__ = 'temporary_changes'
#
#     id = Column(Integer, primary_key=True)
#     user_id = Column(Integer, ForeignKey('users.id'))
#     original_schedule_id = Column(Integer, ForeignKey('schedules.id'))
#     change_date = Column(DateTime)
#     new_subject_id = Column(Integer, ForeignKey('subjects.id'))
#     new_classroom = Column(String(20))
#     new_teacher = Column(String(100))
#     change_type = Column(String(20))  # cancellation, replacement, room_change
#     reason = Column(String(200))
#     source_text = Column(Text)  # Original message that caused the change
#     is_applied = Column(Boolean, default=False)
#     created_at = Column(DateTime, default=datetime.utcnow)
#
# class Homework(Base):
#     __tablename__ = 'homeworks'
#
#     id = Column(Integer, primary_key=True)
#     user_id = Column(Integer, ForeignKey('users.id'))
#     subject_id = Column(Integer, ForeignKey('subjects.id'))
#     description = Column(Text)
#     due_date = Column(DateTime)
#     priority = Column(Integer, default=1)  # 1-3 scale
#     is_completed = Column(Boolean, default=False)
#     estimated_duration = Column(Integer)  # in minutes
#     created_at = Column(DateTime, default=datetime.utcnow)
#
# class WorkloadAnalysis(Base):
#     __tablename__ = 'workload_analysis'
#
#     id = Column(Integer, primary_key=True)
#     user_id = Column(Integer, ForeignKey('users.id'))
#     analysis_date = Column(DateTime)
#     day_of_week = Column(String(10))
#     total_lessons = Column(Integer)
#     difficult_lessons = Column(Integer)
#     workload_score = Column(Float)  # 0-10 scale
#     recommendation = Column(Text)
#     created_at = Column(DateTime, default=datetime.utcnow)