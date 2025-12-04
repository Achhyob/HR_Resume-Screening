from rest_framework import viewsets, permissions, status, parsers
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import Job, Application
from .serializers import (
    JobSerializer, ApplicationSerializer,
    UserRegistrationSerializer, ApplicationStatusUpdateSerializer
)
from .permissions import IsVerifiedHR, IsCandidate


class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = JobSerializer
    permission_classes = [IsVerifiedHR]

    def perform_create(self, serializer):
        serializer.save(posted_by=self.request.user)

    @action(detail=False, methods=['get'])
    def my_jobs(self, request):
        if not request.user.is_hr:
            return Response({"error": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)
        jobs = Job.objects.filter(posted_by=request.user).order_by('-created_at')
        serializer = self.get_serializer(jobs, many=True)
        return Response(serializer.data)


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    # FIX: Add JSONParser to allow status updates, MultiPartParser for file uploads
    parser_classes = (parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser)

    def get_queryset(self):
        # ... (keep existing code) ...
        user = self.request.user
        if user.is_hr:
            return Application.objects.filter(job__posted_by=user).order_by('-applied_at')
        return Application.objects.filter(candidate=user).order_by('-applied_at')

    def perform_create(self, serializer):
        serializer.save(candidate=self.request.user)

    @action(detail=True, methods=['patch'], url_path='update-status')
    def update_status(self, request, pk=None):
        # ... (keep existing code) ...
        application = self.get_object()
        if application.job.posted_by != request.user:
            return Response({"error": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)

        serializer = ApplicationStatusUpdateSerializer(application, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AuthViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# --- Standard Views ---

@ensure_csrf_cookie
def register_view(request):
    if request.user.is_authenticated: return redirect('dashboard')
    return render(request, 'register.html')


@ensure_csrf_cookie
def login_view(request):
    if request.user.is_authenticated: return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    if request.user.is_hr:
        return render(request, 'hr_dashboard.html')
    elif request.user.is_candidate:
        return render(request, 'candidate_dashboard.html')
    else:
        return render(request, 'hr_dashboard.html')