from django.contrib import admin
from .models import Story, Question, StudentResult, StudentAnswer, ReadingXPLog, StudentXPLog, Student, ReadingStory, StudentProgress, ReadingQuestion, ReadingStudentAnswer, ReadingStudentResult
 
admin.site.register(Story)
admin.site.register(Question)
admin.site.register(StudentResult)
admin.site.register(StudentAnswer)
admin.site.register(ReadingStory)
admin.site.register(ReadingQuestion)
admin.site.register(ReadingStudentAnswer)
admin.site.register(ReadingStudentResult)
admin.site.register(Student)
admin.site.register(StudentProgress)
admin.site.register(StudentXPLog)
admin.site.register(ReadingXPLog)