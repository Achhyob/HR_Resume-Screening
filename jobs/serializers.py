from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Job, Application
from django.utils import timezone

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'is_hr', 'is_candidate')
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class JobSerializer(serializers.ModelSerializer):
    posted_by_username = serializers.ReadOnlyField(source='posted_by.username')

    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = ('posted_by', 'created_at')

    def validate_deadline(self, value):
        """Check that the deadline is not in the past."""
        if value and value < timezone.now().date():
            raise serializers.ValidationError("Deadline cannot be in the past.")
        return value

class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.ReadOnlyField(source='job.title')
    candidate_username = serializers.ReadOnlyField(source='candidate.username')

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ('candidate', 'status', 'applied_at')

class ApplicationStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ('status',)