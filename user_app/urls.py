from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework.routers import DefaultRouter

import user_app.views as views  # noqa: PLR0402

router = DefaultRouter()
router.register('students',views.StudentViewSet,basename="students")

urlpatterns = [
    path('verification-info/', TemplateView.as_view(template_name='verification_info.html'),
    name='verification_info'
    ),
    path('register/',view=views.register_student,name="register_student"),
    path("set-password/<uidb64>/<token>/",views.set_password_student,name="set_password"),
    path('login/',view=views.login_student,name="login"),
    path('admin-panel/',views.admin_page,name='admin_panel'),
    path('admin-panel/students/<int:student_id>/approve/',
         view=views.approve_student,name='approve_student'),
    path(route="admin-panel/deac-students/<int:student_id>/",view=views.deactivate_student,name="deactivate_student"),
    path(route='logout/',view= views.logout_student, name='logout_student'),


    #######################################
    ## API ROUTES
    ########################
    path("api/studs/", include(router.urls)),
]
