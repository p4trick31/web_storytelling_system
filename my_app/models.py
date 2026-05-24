from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Story(models.Model):

    CATEGORY_CHOICES = [
        ('Adventure', 'Adventure'),
        ('Fantasy', 'Fantasy'),
        ('Educational', 'Educational'),
    ]

    DIFFICULTY_CHOICES = [
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced'),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=100)
    instructions = models.TextField(blank=True, null=True)
    time_limit=models.IntegerField(
        default=0, blank=True, null=True
    )

    is_active = models.BooleanField(default=False)
        
    video = models.FileField(upload_to='story_videos/', null=True, blank=True)
    content_description = models.TextField()
    
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        return self.title
    
# models.py

class ReadingStory(models.Model):

    CATEGORY_CHOICES=[
        ('Adventure','Adventure'),
        ('Fantasy','Fantasy'),
        ('Educational','Educational')
    ]

    DIFFICULTY_CHOICES=[
        ('Easy','Easy'),
        ('Medium','Medium'),
        ('Hard','Hard')
    ]

    title=models.CharField(
        max_length=255
    )

    category=models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    difficulty=models.CharField(
        max_length=50,
        choices=DIFFICULTY_CHOICES
    )

    content=models.TextField()

    # VOCABULARY
    vocabulary=models.TextField(
        blank=True,
        default=""
    )


    created_at=models.DateTimeField(
        auto_now_add=True
    )

    is_active=models.BooleanField(
        default=True
    )
    question_time_limit = models.IntegerField(
         default=0, blank=True, null=True
    )

    def __str__(self):
        return self.title


# QUESTION MODEL

class Question(models.Model):

    story = models.ForeignKey(
        Story,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    question = models.TextField()

    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)

    correct_answer = models.CharField(max_length=1)

    def __str__(self):
        return self.question
    
class ReadingQuestion(models.Model):

    story=models.ForeignKey(
        ReadingStory,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    question=models.TextField()

    option_a=models.CharField(
        max_length=255
    )

    option_b=models.CharField(
        max_length=255
    )

    option_c=models.CharField(
        max_length=255
    )

    option_d=models.CharField(
        max_length=255
    )

    correct_answer=models.CharField(
        max_length=1
    )

    def __str__(self):
        return self.question
    
class Student(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    student_id = models.CharField(
        max_length=100
    )

    full_name = models.CharField(
        max_length=255
    )

    grade_level = models.CharField(
        max_length=100
    )

    section = models.CharField(
        max_length=100
    )

    profile_info = models.TextField(
        blank=True,
        null=True
    )
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)

    def __str__(self):

        return self.full_name
    
class StudentResult(models.Model):

    student=models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    story=models.ForeignKey(
        Story,
        on_delete=models.CASCADE
    )

    score=models.IntegerField()

    total_questions=models.IntegerField()

    created_at=models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.student.full_name
    

class StudentAnswer(models.Model):

    result=models.ForeignKey(
        StudentResult,
        on_delete=models.CASCADE
    )

    question=models.ForeignKey(
        Question,
        on_delete=models.CASCADE
    )

    selected_answer=models.CharField(
            max_length=1,
    blank=True,
    default=""
    )

    def __str__(self):
        return self.selected_answer

class ReadingStudentAnswer(models.Model):

    result = models.ForeignKey(
        "ReadingStudentResult",
        on_delete=models.CASCADE
    )

    question = models.ForeignKey(
        ReadingQuestion,
        on_delete=models.CASCADE
    )

    selected_answer = models.CharField(
        max_length=1,
        blank=True,
        default=""
    )

    is_correct = models.BooleanField(
        default=False
    )

    def __str__(self):
        return self.selected_answer
    
class ReadingStudentResult(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    story = models.ForeignKey(
        ReadingStory,
        on_delete=models.CASCADE
    )

    score = models.IntegerField(
        default=0
    )

    total_questions = models.IntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return f"{self.student.username} - {self.story.title}"
    

class StudentProgress(models.Model):

    LEVEL_CHOICES = [
        ("Beginner", "Beginner"),
        ("Amateur", "Amateur"),
        ("Skilled", "Skilled"),
        ("Advanced", "Advanced"),
        ("Pro", "Pro"),
    ]

    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="progress"
    )

    total_xp = models.IntegerField(default=0)
    completed_stories = models.IntegerField(default=0)
    completed_quizzes = models.IntegerField(default=0)

    level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default="Beginner"
    )

    next_level_xp = models.IntegerField(default=50)

    progress_percent = models.FloatField(default=0)

    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.full_name} Progress"
    
class StudentXPLog(models.Model):

    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="xp_logs"
    )

    story = models.ForeignKey(
        Story,
        on_delete=models.CASCADE,
        related_name="xp_logs"
    )

    score = models.IntegerField()
    total_questions = models.IntegerField()
    percentage = models.FloatField()

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES
    )

    xp_earned = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.full_name} - {self.story.title} (+{self.xp_earned} XP)"
    
class ReadingXPLog(models.Model):

    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="reading_xp_logs"
    )

    reading_story = models.ForeignKey(
        ReadingStory,
        on_delete=models.CASCADE,
        related_name="xp_logs"
    )

    score = models.IntegerField()
    total_questions = models.IntegerField()
    percentage = models.FloatField()

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES
    )

    xp_earned = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.full_name} - {self.reading_story.title} (+{self.xp_earned} XP)"