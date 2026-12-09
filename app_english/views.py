from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.shortcuts import redirect, render
from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from app_english import forms
from app_english.models import Cours, Exam, Option, Question, Stream, Unit
from user_app.models import Student, User

from .seriliazers import CoursSerializer, StreamSerializer, UnitSerializer


# Create your views here.
def check_information_student_view(request):

    context = {

    }
    return render(request,'checking_signup.html',context)

@login_required
def index(request):
    all_units = Unit.objects.none()
    levels = []
    stream = None

    if request.user.is_superuser:
        all_units = Unit.objects.all()
        levels = all_units.order_by().values_list("level", flat=True).distinct()
    else:
        student = request.user.student
        stream = Stream.objects.filter(name=student.stream, level=student.level).first()
    context = {
        'all_units' : all_units,
        'levels': levels,
        'stream':stream
    }
    return render(request,'index.html',context=context)


#login required for student and admin
@login_required
def cours_view(request, cours_id : int | None = None):
    if request.method == "POST":
        form = forms.CoursForm(request.POST)
        if form.is_valid():
            form.save()

            return redirect('index')
    else :
        #for admin
        if request.user.is_authenticated and request.user.is_superuser:
            cours = Cours.objects.all().filter(id=cours_id).first()
        # for student
        if request.user.is_authenticated and not request.user.is_superuser:
            stream = request.user.student.stream
            level = request.user.student.level
            cours = Cours.objects.filter(
                id = cours_id,
                stream__name=stream,
                level=level
            ).first()

        form = forms.CoursForm()
    context = {
        'cours' : cours,
        'form': form
    }
    return render(request,'cours.html',context=context)

@login_required
def stream_view(request, level=None):
    # only super user can add stream
    form = forms.StreamForm()
    if request.user.is_superuser and request.method == "POST":
        form = forms.StreamForm(request.POST)
        if form.is_valid():
            form.save()
        return redirect('index')

    if request.user.is_authenticated:
        if request.user.is_superuser:
            all_streams = Stream.objects.all()
            stream_by_level = Stream.objects.filter(level=level) if level is not None else all_streams
        else:
            stream = request.user.student.stream
            level = request.user.student.level
            all_streams = Stream.objects.filter(
                name = stream,
                level = level
            )
    else:
        form = forms.StreamForm()
    context = {
        "form" : form,
        "streams" : stream_by_level if request.user.is_superuser else all_streams
    }

    return render(request,'streams.html',context)

@login_required
def unit_view(request, stream_id=None):
    form = forms.UnitForm()
    if request.method == "POST" and request.user.is_superuser:
        form = forms.UnitForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("units")
    if request.user.is_superuser:
        all_units = Unit.objects.select_related("stream").prefetch_related("cours_set")
        if stream_id is not None:
            all_units = all_units.filter(stream_id=stream_id)
    else:
        student = request.user.student
        student_courses = Cours.objects.filter(
            stream__name=student.stream,
            level=student.level,
        ).select_related("stream")
        all_units = Unit.objects.filter(
            level=student.level,
            stream__name=student.stream,
        ).select_related("stream").prefetch_related(
            Prefetch("cours_set", queryset=student_courses)
        )

    context = {
        "form": form,
        "all_units": all_units,
    }
    return render(request, "units.html", context)

@login_required
def exam_view(request):
    if request.method == "POST":
        form = forms.ExamForm(request.POST)

        if form.is_valid():
            form.save()
        return redirect(to="index")
    else:
        all_exams = Exam.objects.all() # this is not correct we need to filter
        #exams by stream and by acadimic level
        form = forms.ExamForm()
    context = {
        'form' : form,
        'all_exams' : all_exams # same here we dont need to get all exams
    }
    return render(request,"exam.html",context)

@login_required
def question_view(request):
    if request.method == "POST":
        form = forms.QuestionForm(request.POST)
        if form.is_valid():
            form.save()
        return redirect(to="index")
    else:
        all_questions = Question.objects.all() # this is not correct we need to filter
        #exams by stream and by acadimic level
        form = forms.QuestionForm()
    context = {
        'form' : form,
        'all_questions' : all_questions
    }
    return render(request,"question.html",context)
@login_required
def options_view(request):
    if request.method == "POST":
        form = forms.OptionForm(request.POST)

        if form.is_valid():
            form.save()
        return redirect(to="index")
    else:
        all_options = Option.objects.all() # this is not correct we need to filter
        #exams by stream and by acadimic level
        form = forms.OptionForm()
    context = {
        'form' : form,
        'all_options' : all_options
    }
    return render(request,"question.html",context)



##################################################
# View Django rest_framework
##################################################

class StreamViewSet(viewsets.ModelViewSet):

    """
        if user is Superuser :
            Get all streams and filter by level :::
            Stream.objects.filter(level=level)
            the admin ca create stream
        else:
            Get only his stream.
            student = request.user.student
            level_student = student.level
            stream_name = student.stream
            we get something like this =>
            Stream.objects.filter(level=level_student, name = stream_name)
    """

    serializer_class = StreamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if isinstance(user, User) and user.is_staff:
            return Stream.objects.all()
        if isinstance(user, Student):
            return Stream.objects.filter(
                stream=user.stream,
                level=user.level,
            )
        return Stream.objects.none()


class UnitViewSet(viewsets.ModelViewSet):
    """
    A simple ViewSet for viewing and editing the units
    """
    serializer_class = UnitSerializer
    permission_classes = [IsAdminUser]
    queryset = Unit.objects.all()

class CoursViewSet(viewsets.ModelViewSet):
    serializer_class = CoursSerializer
    permission_classes = [IsAdminUser]
    queryset = Cours.objects.all()
