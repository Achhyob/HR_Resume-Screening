from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from jobs.models import Application
from .utils import load_models, extract_text_from_file, preprocess_text
import logging

logger = logging.getLogger(__name__)

# --- OPTIMIZATION: Load Models Once ---
# Loading models is heavy. We load them globally so we don't
# reload the file from disk on every single button click.
try:
    GLOBAL_MODEL, GLOBAL_VECTORIZER, GLOBAL_ENCODER = load_models()
except Exception as e:
    logger.error(f"Failed to load AI models on startup: {e}")
    GLOBAL_MODEL, GLOBAL_VECTORIZER, GLOBAL_ENCODER = None, None, None


# --- 1. Manual Page View (Standard HTTP) ---
@login_required
def screen_resume(request):
    """
    Allows HR to manually upload a file to check the category via standard form submission.
    """
    # FIX: Updated to match the template's 'is_verified_hr'
    if not getattr(request.user, 'is_verified_hr', False) and not request.user.is_superuser:
        return render(request, '403.html', status=403)

    context = {}

    if request.method == 'POST' and request.FILES.get('resume'):
        uploaded_file = request.FILES['resume']

        # 1. Extract Text
        raw_text = extract_text_from_file(uploaded_file)
        if not raw_text or not raw_text.strip():
            context['error'] = "Could not extract text. Please ensure the PDF/TXT is not empty or image-based."
            return render(request, 'screen_resume.html', context)

        # 2. Check Model Availability
        if not GLOBAL_MODEL or not GLOBAL_VECTORIZER:
            context['error'] = "AI Model unavailable. Please contact admin."
            return render(request, 'screen_resume.html', context)

        try:
            # 3. Preprocess & Vectorize
            cleaned_text = preprocess_text(raw_text)

            # transform expects an iterable (list), returns sparse matrix
            # toarray() converts it to the dense format your Scratch SVM expects
            vectorized_text = GLOBAL_VECTORIZER.transform([cleaned_text]).toarray()

            # 4. Predict
            # Returns ID (e.g., 0)
            prediction_idx = GLOBAL_MODEL.predict(vectorized_text)[0]

            # 5. Decode (e.g., 0 -> "Data Science")
            # inverse_transform expects list, returns list
            predicted_category = GLOBAL_ENCODER.inverse_transform([prediction_idx])[0]

            context['result'] = predicted_category
            context['filename'] = uploaded_file.name
            context['preview_text'] = raw_text[:300] + "..."

        except Exception as e:
            logger.error(f"Prediction error: {e}")
            context['error'] = f"Prediction failed: {str(e)}"

    return render(request, 'screen_resume.html', context)


# --- 2. API View for Manual Upload (New for Dashboard) ---
@login_required
def predict_upload_api(request):
    """
    API View to allow HR to upload a file via AJAX (from Dashboard) and get a prediction JSON.
    """
    if not getattr(request.user, 'is_verified_hr', False) and not request.user.is_superuser:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    if request.method == 'POST' and request.FILES.get('resume'):
        uploaded_file = request.FILES['resume']

        # 1. Extract
        raw_text = extract_text_from_file(uploaded_file)
        if not raw_text or not raw_text.strip():
            return JsonResponse({'error': "Could not extract text from file."}, status=400)

        # 2. Check Models
        if not GLOBAL_MODEL or not GLOBAL_VECTORIZER:
            return JsonResponse({'error': "AI Models not loaded."}, status=500)

        try:
            # 3. Predict
            cleaned_text = preprocess_text(raw_text)
            vectorized_text = GLOBAL_VECTORIZER.transform([cleaned_text]).toarray()
            prediction_idx = GLOBAL_MODEL.predict(vectorized_text)[0]
            predicted_category = GLOBAL_ENCODER.inverse_transform([prediction_idx])[0]

            return JsonResponse({
                'category': predicted_category,
                'preview': raw_text[:200] + "...",
                'status': 'success'
            })
        except Exception as e:
            logger.error(f"Manual API Prediction Error: {e}")
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'No file uploaded'}, status=400)


# --- 3. API View for Existing Applications ---
@login_required
def predict_candidate(request, application_id):
    """
    AJAX endpoint to predict category for an existing application.
    """
    # FIX: Updated to match 'is_verified_hr'
    if not getattr(request.user, 'is_verified_hr', False) and not request.user.is_superuser:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    try:
        application = Application.objects.get(id=application_id)

        if not application.resume:
            return JsonResponse({'error': 'No resume uploaded for this applicant'}, status=400)

        # Use Global Models
        if not GLOBAL_MODEL or not GLOBAL_VECTORIZER:
            return JsonResponse({'error': 'AI Model configuration error (missing vectorizer)'}, status=500)

        # Open the file stored in Django safely
        raw_text = ""
        try:
            # We open the file context to ensure it handles S3/Local storage correctly
            with application.resume.open('rb') as f:
                raw_text = extract_text_from_file(f)
        except FileNotFoundError:
            return JsonResponse({'error': 'Resume file missing from storage'}, status=404)
        except Exception as e:
            return JsonResponse({'error': f"Error reading file: {str(e)}"}, status=500)

        if not raw_text or not raw_text.strip():
            return JsonResponse({'error': 'Resume text unreadable'}, status=400)

        # Predict
        cleaned_text = preprocess_text(raw_text)
        vectorized_text = GLOBAL_VECTORIZER.transform([cleaned_text]).toarray()

        prediction_idx = GLOBAL_MODEL.predict(vectorized_text)[0]
        predicted_category = GLOBAL_ENCODER.inverse_transform([prediction_idx])[0]

        return JsonResponse({
            'category': predicted_category,
            'status': 'success'
        })

    except Application.DoesNotExist:
        return JsonResponse({'error': 'Application not found'}, status=404)
    except Exception as e:
        logger.error(f"API Prediction Error: {e}")
        return JsonResponse({'error': str(e)}, status=500)