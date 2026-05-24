from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
import re, json
from django.db.models import Avg, Count, Sum
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required,user_passes_test
from .models import Story,Question,Student, StudentResult,StudentProgress, ReadingXPLog, StudentXPLog, StudentAnswer, ReadingStory, ReadingQuestion, ReadingStudentResult, ReadingStudentAnswer

def home(request):
    return render(request,'index.html')

def is_admin(user):
    return user.is_staff or user.is_superuser

def user_login(request):

    if request.user.is_authenticated:

        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_dashboard')

        return redirect('dashboard')

    if request.method == 'POST':

        username=request.POST.get('username')
        password=request.POST.get('password')

        user=authenticate(request,username=username,password=password)

        if user is not None:

            if user.is_active:

                login(request,user)

                if user.is_staff or user.is_superuser:
                    return redirect('admin_dashboard')

                return redirect('dashboard')

            else:
                messages.error(request,"Your account is inactive.")

        else:
            messages.error(request,"Invalid username or password.")

    return render(request,'index.html')

@login_required
def admin_dashboard(request):

    # =====================================
    # SECURITY
    # =====================================

    if not request.user.is_staff and not request.user.is_superuser:
        return redirect('home')

    # =====================================
    # TOTAL COUNTS
    # =====================================

    total_students = Student.objects.filter(
        user__is_superuser=False
    ).count()

    total_video_stories = Story.objects.count()

    total_reading_stories = ReadingStory.objects.count()

    total_quiz_attempts = (
        StudentResult.objects.count() +
        ReadingStudentResult.objects.count()
    )

    # =====================================
    # AVERAGE SCORE
    # =====================================

    video_avg = StudentResult.objects.aggregate(
        avg=Avg("score")
    )["avg"] or 0

    reading_avg = ReadingStudentResult.objects.aggregate(
        avg=Avg("score")
    )["avg"] or 0

    average_score = round(
        (video_avg + reading_avg) / 2,
        1
    )

    # =====================================
    # COMPLETION RATE
    # =====================================

    total_completed = total_quiz_attempts

    total_possible = (
        total_students *
        (total_video_stories + total_reading_stories)
    )

    if total_possible > 0:

        completion_rate = round(
            (total_completed / total_possible) * 100,
            1
        )

    else:

        completion_rate = 0

    # =====================================
    # TOP STUDENTS
    # =====================================

    top_students = StudentProgress.objects.select_related(
        "student"
    ).order_by(
        "-total_xp"
    )[:5]

    # =====================================
    # RECENT ACTIVITIES
    # =====================================

    recent_video = StudentResult.objects.select_related(
        "student",
        "story"
    ).order_by("-created_at")[:5]

    recent_reading = ReadingStudentResult.objects.select_related(
        "student",
        "story"
    ).order_by("-created_at")[:5]

    recent_activities = []

    for item in recent_video:

        recent_activities.append({

            "name": item.student.full_name,
            "story": item.story.title,
            "score": item.score,
            "type": "Video Story",
            "date": item.created_at

        })

    for item in recent_reading:

        recent_activities.append({

            "name": item.student.username,
            "story": item.story.title,
            "score": item.score,
            "type": "Reading Story",
            "date": item.created_at

        })

    recent_activities.sort(
        key=lambda x: x["date"],
        reverse=True
    )

    recent_activities = recent_activities[:10]

    # =====================================
    # POPULAR VIDEO STORIES
    # =====================================

    popular_video = Story.objects.annotate(
        total_attempts=Count("studentresult")
    ).order_by("-total_attempts")[:5]

    # =====================================
    # POPULAR READING STORIES
    # =====================================

    popular_reading = ReadingStory.objects.annotate(
        total_attempts=Count("readingstudentresult")
    ).order_by("-total_attempts")[:5]

    # =====================================
    # RANK DISTRIBUTION
    # =====================================

    beginner_count = StudentProgress.objects.filter(
        level="Beginner"
    ).count()

    amateur_count = StudentProgress.objects.filter(
        level="Amateur"
    ).count()

    skilled_count = StudentProgress.objects.filter(
        level="Skilled"
    ).count()

    advanced_count = StudentProgress.objects.filter(
        level="Advanced"
    ).count()

    pro_count = StudentProgress.objects.filter(
        level="Pro"
    ).count()

    # =====================================
    # ACTIVE TODAY
    # =====================================

    today = timezone.now().date()

    active_today = (
        StudentResult.objects.filter(
            created_at__date=today
        ).count()

        +

        ReadingStudentResult.objects.filter(
            created_at__date=today
        ).count()
    )

    # =====================================
    # TOTAL XP EARNED
    # =====================================

    total_xp_earned = StudentProgress.objects.aggregate(
        total=Sum("total_xp")
    )["total"] or 0

    # =====================================
    # PASSED / FAILED
    # =====================================

    passed_students = StudentResult.objects.filter(
        score__gte=5
    ).count()

    failed_students = StudentResult.objects.filter(
        score__lt=5
    ).count()

    # =====================================
    # CONTEXT
    # =====================================

    context = {

        "total_students": total_students,
        "total_video_stories": total_video_stories,
        "total_reading_stories": total_reading_stories,
        "total_quiz_attempts": total_quiz_attempts,
        "average_score": average_score,
        "completion_rate": completion_rate,
        "top_students": top_students,
        "recent_activities": recent_activities,
        "popular_video": popular_video,
        "popular_reading": popular_reading,
        "beginner_count": beginner_count,
        "amateur_count": amateur_count,
        "skilled_count": skilled_count,
        "advanced_count": advanced_count,
        "pro_count": pro_count,
        "active_today": active_today,
        "total_xp_earned": total_xp_earned,
        "passed_students": passed_students,
        "failed_students": failed_students

    }

    return render(
        request,
        "admin_pages/admin_dashboard.html",
        context
    )

def user_logout(request):
    logout(request)
    return redirect('home')

@login_required
@user_passes_test(is_admin)
def admin_stories(request):

    stories=Story.objects.all()

    context={
        'stories':stories
    }

    return render(request,'admin_pages/stories_page.html',context)

@login_required
@user_passes_test(is_admin)
def admin_reports(request):

    context={}

    return render(request,'admin_pages/reports.html',context)

def add_story(request):

    if request.method == "POST":

        Story.objects.create(
            title=request.POST.get('title'),
            category=request.POST.get('category'),
            difficulty=request.POST.get('difficulty'),
            content_description=request.POST.get('content_description'),
            video=request.FILES.get('video')
        )

        return redirect('admin_stories')

def edit_story(request,id):

    story=get_object_or_404(Story,id=id)

    if request.method == "POST":

        story.instructions=request.POST.get("instructions")
        story.time_limit=request.POST.get(
            "time_limit"
        )

        story.is_active=("is_active" in request.POST)

        story.save()

        return redirect('edit_story',id=story.id)

    context={
        'story':story
    }

    return render(request,'admin_pages/edit_stories.html',context)

def add_question(request,story_id):

    story=get_object_or_404(Story,id=story_id)

    if request.method == "POST":

        Question.objects.create(
            story=story,
            question=request.POST.get("question"),
            option_a=request.POST.get("option_a"),
            option_b=request.POST.get("option_b"),
            option_c=request.POST.get("option_c"),
            option_d=request.POST.get("option_d"),
            correct_answer=request.POST.get("correct_answer")
        )

    return redirect('edit_story',id=story.id)

def update_question(request,id):

    question=get_object_or_404(Question,id=id)

    if request.method == "POST":

        question.question=request.POST.get("question")
        question.option_a=request.POST.get("option_a")
        question.option_b=request.POST.get("option_b")
        question.option_c=request.POST.get("option_c")
        question.option_d=request.POST.get("option_d")
        question.correct_answer=request.POST.get("correct_answer")

        question.save()

    return redirect('edit_story',id=question.story.id)

def delete_question(request,id):

    question=get_object_or_404(Question,id=id)

    story_id=question.story.id

    question.delete()

    return redirect('edit_story',id=story_id)

def student_signup(request):

    if request.method == "POST":

        student_id=request.POST.get("student_id")
        full_name=request.POST.get("full_name")
        grade_level=request.POST.get("grade_level")
        section=request.POST.get("section")
        profile_info=request.POST.get("profile_info")
        username=request.POST.get("username")
        password=request.POST.get("password")

        if User.objects.filter(username=username).exists():

            messages.error(request,"Username already exists.")

            return redirect('/')

        try:

            user=User.objects.create_user(
                username=username,
                password=password
            )

            Student.objects.create(
                user=user,
                student_id=student_id,
                full_name=full_name,
                grade_level=grade_level,
                section=section,
                profile_info=profile_info
            )

            messages.success(request,"Account created successfully.")

            return redirect('/')

        except Exception as e:

            messages.error(request,"Something went wrong.")

            return redirect('/')

    return redirect('/')

def student_login(request):

    if request.method == "POST":

        username=request.POST.get("username")
        password=request.POST.get("password")

        user=authenticate(request,username=username,password=password)

        if user is not None:

            login(request,user)

            return redirect('student_dashboard')

        else:

            messages.error(request,"Invalid username or password.")

            return redirect('/')

    return redirect('/')


def student_dashboard(request):

    stories = Story.objects.filter(
        is_active=True
    )

    reading_stories = ReadingStory.objects.filter(
        is_active=True
    )

    student, created = Student.objects.get_or_create(

        user=request.user,

        defaults={
            'student_id': 'N/A',
            'full_name': request.user.username,
            'grade_level': 'N/A',
            'section': 'N/A',
            'profile_info': 'N/A'
        }

    )

    # =========================
    # NORMAL STORY RESULTS
    # =========================

    completed_story_ids = StudentResult.objects.filter(
        student=student
    ).values_list(
        'story_id',
        flat=True
    )

    results = StudentResult.objects.filter(
        student=student
    ).prefetch_related(
        'studentanswer_set',
        'studentanswer_set__question',
        'story'
    )

    # =========================
    # READING STORY RESULTS
    # =========================

    completed_reading_story_ids = ReadingStudentResult.objects.filter(
        student=request.user
    ).values_list(
        'story_id',
        flat=True
    )

    reading_results = ReadingStudentResult.objects.filter(
        student=request.user
    ).prefetch_related(
        'readingstudentanswer_set',
        'readingstudentanswer_set__question',
        'story'
    ).order_by("-created_at")

    # =========================
    # CONTEXT
    # =========================

    context = {

        'stories': stories,

        'reading_stories': reading_stories,

        'completed_story_ids': completed_story_ids,

        'results': results,

        'completed_reading_story_ids': completed_reading_story_ids,

        'reading_results': reading_results

    }

    return render(
        request,
        'student_pages/student_dashboard.html',
        context
    )


def answer_questions(request, id):

    story = get_object_or_404(Story, id=id)
    questions = story.questions.all()

    results = []
    score = 0

    if request.method == "POST":

        # =========================
        # CALCULATE SCORE
        # =========================
        for question in questions:

            selected_answer = request.POST.get(
                f'question_{question.id}'
            ) or "None"

            is_correct = selected_answer == question.correct_answer

            if is_correct:
                score += 1

            results.append({
                'question': question.question,
                'selected': selected_answer,
                'correct': question.correct_answer,
                'is_correct': is_correct
            })

        # =========================
        # GET OR CREATE STUDENT
        # =========================
        student, created = Student.objects.get_or_create(
            user=request.user,
            defaults={
                'student_id': 'N/A',
                'full_name': request.user.username,
                'grade_level': 'N/A',
                'section': 'N/A',
                'profile_info': 'N/A'
            }
        )

        # =========================
        # SAVE RESULT
        # =========================
        result = StudentResult.objects.create(
            student=student,
            story=story,
            score=score,
            total_questions=questions.count()
        )

        # =========================
        # SAVE ANSWERS
        # =========================
        for question in questions:

            selected_answer = request.POST.get(
                f'question_{question.id}'
            ) or "None"

            StudentAnswer.objects.create(
                result=result,
                question=question,
                selected_answer=selected_answer
            )

        # =========================
        # XP SYSTEM
        # =========================
        total_questions = questions.count()
        percentage = (score / total_questions) * 100

        difficulty = story.difficulty.lower()

        if difficulty in ["easy", "beginner"]:
            xp_gain = 30 if percentage >= 75 else 15

        elif difficulty in ["medium", "intermediate"]:
            xp_gain = 60 if percentage >= 75 else 30

        elif difficulty in ["hard", "advanced"]:
            xp_gain = 100 if percentage >= 75 else 50

        else:
            xp_gain = 20

        # =========================
        # SAVE XP HISTORY LOG
        # =========================
        StudentXPLog.objects.create(
            student=student,
            story=story,
            score=score,
            total_questions=total_questions,
            percentage=percentage,
            difficulty=difficulty,
            xp_earned=xp_gain
        )

        # =========================
        # STUDENT PROGRESS
        # =========================
        progress, created = StudentProgress.objects.get_or_create(
            student=student
        )

        progress.total_xp += xp_gain
        progress.completed_stories += 1
        progress.completed_quizzes += 1

        # =========================
        # LEVEL SYSTEM
        # =========================
        if progress.total_xp < 50:
            progress.level = "Beginner"
            next_xp = 50

        elif progress.total_xp < 100:
            progress.level = "Amateur"
            next_xp = 100

        elif progress.total_xp < 175:
            progress.level = "Skilled"
            next_xp = 175

        elif progress.total_xp < 300:
            progress.level = "Advanced"
            next_xp = 300

        else:
            progress.level = "Pro"
            next_xp = 500

        progress.next_level_xp = next_xp
        progress.progress_percent = min(
            (progress.total_xp / next_xp) * 100,
            100
        )

        progress.save()

        # =========================
        # CONTEXT
        # =========================
        return render(request, 'student_pages/answer_questions.html', {
            'story': story,
            'questions': questions,
            'results': results,
            'score': score,
            'total': total_questions,
            'submitted': True,
            'xp_gain': xp_gain,
            'percentage': round(percentage, 2),
            'level': progress.level,
            'total_xp': progress.total_xp
        })

    return render(request, 'student_pages/answer_questions.html', {
        'story': story,
        'questions': questions
    })

@login_required
@user_passes_test(is_admin)
def admin_reading_stories(request):

    stories=ReadingStory.objects.all()

    context={
        'stories':stories
    }

    return render(
        request,
        'admin_pages/reading_stories.html',
        context
    )

@login_required
@user_passes_test(is_admin)
def create_reading_story(request):

    if request.method=="POST":

        title=request.POST.get("title")

        category=request.POST.get("category")

        difficulty=request.POST.get("difficulty")

        content=request.POST.get("content")

        vocabulary=request.POST.get("vocabulary")

        ReadingStory.objects.create(

            title=title,

            category=category,

            difficulty=difficulty,

            content=content,

            vocabulary=vocabulary
        )

        return redirect(
            'admin_reading_stories'
        )

    return render(
        request,
        'admin_pages/create_reading_story.html'
    )

def read_story(request, id):

    story = get_object_or_404(
        ReadingStory,
        id=id
    )

    pages = story.content.split("===PAGE===")

    vocabulary_dict = {}

    if story.vocabulary:

        lines = story.vocabulary.splitlines()

        for line in lines:

            if "=" in line:

                word, meaning = line.split("=", 1)

                vocabulary_dict[word.strip()] = meaning.strip()

    highlighted_pages = []

    for page in pages:

        updated_page = page

        for word, meaning in vocabulary_dict.items():

            pattern = rf'\b({re.escape(word)})\b'

            replacement = f'''
<span class="highlight">
\\1
<span class="tooltip">
{meaning}
</span>
</span>
'''

            updated_page = re.sub(
                pattern,
                replacement,
                updated_page,
                flags=re.IGNORECASE
            )

        highlighted_pages.append(updated_page)

    # CHECK IF STUDENT ALREADY ANSWERED

    reading_result = ReadingStudentResult.objects.filter(
        student=request.user,
        story=story
    ).prefetch_related(
        'readingstudentanswer_set',
        'readingstudentanswer_set__question'
    ).first()

    context = {

        'story': story,
        'pages': highlighted_pages,

        # RESULT
        'reading_result': reading_result,

        # ANSWERS HISTORY
        'reading_answers':
        reading_result.readingstudentanswer_set.all()
        if reading_result else None

    }

    return render(
        request,
        'student_pages/read_story.html',
        context
    )

@login_required
@user_passes_test(is_admin)
def edit_reading_story(request,id):

    story=get_object_or_404(
        ReadingStory,
        id=id
    )
    questions=ReadingQuestion.objects.filter(
        story=story
    )

    if request.method=="POST":

        story.title=request.POST.get("title")

        story.category=request.POST.get("category")

        story.difficulty=request.POST.get("difficulty")

        story.question_time_limit = int(
            request.POST.get(
                "question_time_limit",
                5
            )
        )

        story.content=request.POST.get("content")

        story.vocabulary=request.POST.get("vocabulary")

        story.is_active=True if request.POST.get("is_active") else False

        story.save()



        # SAVE NEW QUESTIONS

        questions_data = request.POST.get("questions_data")

        if questions_data:

            questions = json.loads(questions_data)

            existing_ids = []

            for q in questions:

                question_id = q.get("id")

                # EXISTING QUESTION
                if question_id:

                    try:

                        question = ReadingQuestion.objects.get(
                            id=question_id,
                            story=story
                        )

                        question.question = q['question']
                        question.option_a = q['option_a']
                        question.option_b = q['option_b']
                        question.option_c = q['option_c']
                        question.option_d = q['option_d']
                        question.correct_answer = q['correct_answer']

                        question.save()

                        existing_ids.append(question.id)

                    except ReadingQuestion.DoesNotExist:
                        pass

                # NEW QUESTION
                else:

                    new_question = ReadingQuestion.objects.create(

                        story=story,

                        question=q['question'],

                        option_a=q['option_a'],

                        option_b=q['option_b'],

                        option_c=q['option_c'],

                        option_d=q['option_d'],

                        correct_answer=q['correct_answer']

                    )

                    existing_ids.append(new_question.id)

            # DELETE REMOVED QUESTIONS
            ReadingQuestion.objects.filter(
                story=story
            ).exclude(id__in=existing_ids).delete()

        return redirect(
            'admin_reading_stories'
        )

    pages=story.content.split(
        "===PAGE==="
    )

    vocabulary_list=[]

    if story.vocabulary:

        lines=story.vocabulary.splitlines()

        for line in lines:

            if "=" in line:

                word,meaning=line.split(
                    "=",
                    1
                )

                vocabulary_list.append({

                    'word':word,

                    'meaning':meaning

                })

    # LOAD QUESTIONS

    questions=ReadingQuestion.objects.filter(
        story=story
    )

    context={

        'story':story,

        'pages':pages,

        'vocabulary_list':vocabulary_list,

        'questions':questions

    }

    return render(
        request,
        'admin_pages/edit_reading_story.html',
        context
    )

@login_required
@user_passes_test(is_admin)
def delete_reading_story(request,id):

    story=get_object_or_404(
        ReadingStory,
        id=id
    )

    story.delete()

    return redirect(
        'admin_reading_stories'
    )


@login_required
@user_passes_test(is_admin)
def toggle_reading_story(request,id):

    story=get_object_or_404(
        ReadingStory,
        id=id
    )

    story.is_active=not story.is_active

    story.save()

    return redirect(
        'admin_reading_stories'
    )

@login_required
def answer_reading_story(request, story_id):

    story = get_object_or_404(
        ReadingStory,
        id=story_id
    )

    questions = ReadingQuestion.objects.filter(
        story=story
    )

    # CHECK IF ALREADY ANSWERED
    existing_result = ReadingStudentResult.objects.filter(
        student=request.user,
        story=story
    ).first()

    if existing_result:

        return redirect(
            'read_story',
            id=story.id
        )

    if request.method == "POST":

        score = 0

        # CREATE RESULT
        result = ReadingStudentResult.objects.create(

            student=request.user,

            story=story,

            total_questions=questions.count()

        )

        # SAVE ANSWERS
        for q in questions:

            student_answer = request.POST.get(
                f"question_{q.id}"
            )

            is_correct = (
                student_answer == q.correct_answer
            )

            if is_correct:
                score += 1

            ReadingStudentAnswer.objects.create(

                result=result,

                question=q,

                selected_answer=student_answer,

                is_correct=is_correct

            )

        # UPDATE SCORE
        result.score = score
        result.save()

        # =========================
        # STUDENT PROFILE
        # =========================

        student, created = Student.objects.get_or_create(

            user=request.user,

            defaults={

                'student_id': 'N/A',

                'full_name': request.user.username,

                'grade_level': 'N/A',

                'section': 'N/A',

                'profile_info': 'N/A'

            }

        )

        # =========================
        # XP CALCULATION
        # =========================

        total_questions = questions.count()

        percentage = (
            score / total_questions
        ) * 100

        xp_gain = 0

        difficulty = story.difficulty.lower()

        # EASY
        if difficulty == "easy":

            if percentage >= 75:
                xp_gain = 30
            else:
                xp_gain = 15

        # MEDIUM
        elif difficulty == "medium":

            if percentage >= 75:
                xp_gain = 60
            else:
                xp_gain = 30

        # HARD
        elif difficulty == "hard":

            if percentage >= 75:
                xp_gain = 100
            else:
                xp_gain = 50

        else:

            xp_gain = 20

        ReadingXPLog.objects.create(
            student=student,
            reading_story=story,
            score=score,
            total_questions=total_questions,
            percentage=percentage,
            difficulty=difficulty,
            xp_earned=xp_gain
        )

        # =========================
        # STUDENT PROGRESS
        # =========================

        progress, created = StudentProgress.objects.get_or_create(

            student=student

        )

        # ADD XP
        progress.total_xp += xp_gain

        # ADD COMPLETED
        progress.completed_stories += 1

        progress.completed_quizzes += 1

        # =========================
        # LEVEL SYSTEM
        # =========================

        if progress.total_xp < 50:

            progress.level = "Beginner"

            next_xp = 50

        elif progress.total_xp < 100:

            progress.level = "Amateur"

            next_xp = 100

        elif progress.total_xp < 175:

            progress.level = "Skilled"

            next_xp = 175

        elif progress.total_xp < 300:

            progress.level = "Advanced"

            next_xp = 300

        else:

            progress.level = "Pro"

            next_xp = 500

        progress.next_level_xp = next_xp

        # PROGRESS PERCENT
        progress.progress_percent = min(

            (progress.total_xp / next_xp) * 100,

            100

        )

        # SAVE PROGRESS
        progress.save()

        # REDIRECT
        return redirect(
            'student_dashboard'
        )

    return render(

        request,

        "student_pages/answer_reading_story.html",

        {

            "story": story,

            "questions": questions,

            "time_limit": story.question_time_limit

        }

    )

@login_required
def student_profile(request):

    student = Student.objects.get(user=request.user)

    if request.method == "POST":

        student.full_name = request.POST.get("full_name")
        student.student_id = request.POST.get("student_id")
        student.grade_level = request.POST.get("grade_level")
        student.section = request.POST.get("section")
        student.profile_info = request.POST.get("profile_info")

        if "profile_picture" in request.FILES:
            student.profile_picture = request.FILES["profile_picture"]

        student.save()

    return render(request, "student_pages/student_profile.html", {
        "student": student
    })

@login_required
def my_progress(request):

    # =========================
    # GET STUDENT OBJECT
    # =========================
    student, created = Student.objects.get_or_create(
        user=request.user,
        defaults={
            "student_id": request.user.username,
            "full_name": request.user.username,
            "grade_level": "N/A",
            "section": "N/A",
            "profile_info": ""
        }
    )

    # =========================
    # GET PROGRESS (SOURCE OF TRUTH)
    # =========================
    progress, created = StudentProgress.objects.get_or_create(
        student=student
    )

    # 👉 ALWAYS USE DATABASE XP (NOT computed)
    total_xp = progress.total_xp
    print(total_xp)


    # =========================
    # QUIZ RESULTS (Story Quiz)
    # =========================
    quiz_results = StudentResult.objects.select_related("story").filter(
        student=student
    ).order_by("-created_at")


    # =========================
    # READING RESULTS
    # =========================
    reading_results = ReadingStudentResult.objects.filter(
        student=request.user
    ).select_related("story")


    # =========================
    # COMBINED COMPLETED LIST
    # =========================
    completed_all = []

    for r in quiz_results:

        xp_log = StudentXPLog.objects.filter(
            student=student,
            story=r.story
        ).order_by("-id").first()
            
        completed_all.append({
            "id": f"q{r.id}",
            "type": "quiz",
            "title": r.story.title,
            "difficulty": r.story.difficulty,
            "date": r.created_at,
            "score": r.score,
            "total": r.total_questions,
            "xp": xp_log.xp_earned if xp_log else 0
        })

    for r in reading_results:
        xp_log = ReadingXPLog.objects.filter(
            student=student,
            reading_story=r.story
        ).first()
        completed_all.append({
            "id": f"r{r.id}",
            "type": "reading",
            "title": r.story.title,
            "difficulty": r.story.difficulty,
            "date": r.created_at,
            "score": r.score,
            "total": r.total_questions,
            "xp": xp_log.xp_earned if xp_log else 0
        })


    # =========================
    # SORT (safe fix: convert to string sorting issue avoided)
    # =========================
    completed_all.sort(key=lambda x: int(x["id"][1:]), reverse=True)


    # =========================
    # LEVEL SYSTEM (FROM DB XP)
    # =========================
    if total_xp < 50:
        level = "Beginner"
        next_level = 50

    elif total_xp < 100:
        level = "Amateur"
        next_level = 100

    elif total_xp < 175:
        level = "Skilled"
        next_level = 175

    elif total_xp < 300:
        level = "Advanced"
        next_level = 300

    else:
        level = "Pro"
        next_level = 500


    # =========================
    # PROGRESS %
    # =========================
    progress_percent = min((total_xp / next_level) * 100, 100)


    # =========================
    # SAVE PROGRESS TO DB (SYNC)
    # =========================
    progress.level = level
    progress.next_level_xp = next_level
    progress.progress_percent = progress_percent
    progress.completed_stories = len(completed_all)
    progress.completed_quizzes = quiz_results.count() + reading_results.count()
    progress.save()


    # =========================
    # COUNTS
    # =========================
    completed_count = len(completed_all)
    quiz_count = quiz_results.count()
    reading_count = reading_results.count()


    # =========================
    # RENDER
    # =========================
    return render(request, "student_pages/my_progress.html", {
        "student": student,
        "completed_stories": completed_all,
        "completed_quiz": completed_all,
        "total_xp": total_xp,
        "level": level,
        "next_level": next_level,
        "progress_percent": progress_percent,
        "completed_count": completed_count,
        "quiz_count": quiz_count,
        "reading_count": reading_count,
        "progress": progress
    })

def update_student_progress(student):

    progress, created = StudentProgress.objects.get_or_create(
        student=student
    )

    completed = student.user.readingstudentresult_set.all()

    completed_count = completed.count()

    xp = completed_count * 25

    # LEVEL SYSTEM
    if xp < 50:
        level = "Beginner"
        next_xp = 50

    elif xp < 100:
        level = "Amateur"
        next_xp = 100

    elif xp < 175:
        level = "Skilled"
        next_xp = 175

    elif xp < 300:
        level = "Advanced"
        next_xp = 300

    else:
        level = "Pro"
        next_xp = 500

    progress.total_xp = xp
    progress.completed_stories = completed_count
    progress.completed_quizzes = completed_count
    progress.level = level
    progress.next_level_xp = next_xp
    progress.progress_percent = min((xp / next_xp) * 100, 100)

    progress.save()

    return progress

@login_required
@user_passes_test(is_admin)
def admin_students(request):

    students = Student.objects.select_related(
            "user",
            "progress"
        ).prefetch_related(
            "studentresult_set",
            "user__readingstudentresult_set"
        ).filter(
            user__is_superuser=False
        ).order_by(
            "-progress__total_xp"
        )
    context = {
        "students": students
    }

    return render(
        request,
        "admin_pages/student_list.html",
        context
    )