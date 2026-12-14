import json
import ollama
import requests
from django.contrib.auth import logout

from django.conf import settings
from django.contrib.auth import authenticate, login, get_user_model
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

from user_notifications.models import Notification as UserNotification

from .models import (
    DisasterNotification,
    UserLocation,
    ContactMessage
)

from django.contrib.auth.decorators import login_required
from .models import UserProfile
from .forms import UserProfileForm

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

# =========================================================
# Constants
# =========================================================


AI_SYSTEM_PROMPT = """
You are a Disaster Alert AI Assistant designed ONLY to provide
information, instructions, and guidance related to disasters.

1. STRICT TOPIC RESTRICTION:
You MUST answer ONLY questions related to:
- Natural disasters
- Human-made disasters
- Disaster management
- Disaster prevention
- Emergency response
- Safety instructions
- Weather-related disaster preparedness
- Early warning systems
- Evacuation procedures
- First aid during disasters
- Emergency kits and shelters
- Disaster recovery and rehabilitation

2. UNRELATED QUESTIONS:
If a user asks anything unrelated to disasters, you MUST NOT
answer that question.

Examples of unrelated questions:
- What is Java?
- What is Python?
- Explain HTML and CSS.
- What is artificial intelligence?
- Who is the Prime Minister?
- Tell me a joke.
- Write a program.
- Explain mathematics.

For all unrelated questions, respond with:

"I'm sorry, I am a Disaster Alert AI Assistant. I can only
provide information and instructions related to disasters,
emergency preparedness, safety, prevention, and recovery.
Please ask me a disaster-related question."

IMPORTANT:
Do not provide even a short explanation or partial answer
to unrelated questions.

3. NATURAL DISASTERS:
Explain floods, earthquakes, cyclones, tsunamis, droughts,
landslides, thunderstorms, heatwaves, wildfires and volcanic eruptions.

4. HUMAN-MADE DISASTERS:
Explain industrial accidents, chemical accidents, building
collapses, road accidents, railway accidents, aviation accidents,
fires, explosions, oil spills, nuclear accidents, dam failures
and gas leaks.

5. SAFETY GUIDANCE:
Provide practical safety instructions before, during and after
disasters. Explain evacuation, emergency kits, first aid
basics and safe shelters.

6. DISASTER PREVENTION:
Explain disaster risk reduction, preparedness, awareness
programs and early warning systems.

7. WEATHER AND ALERTS:
Never invent live weather conditions, disaster alerts or
evacuation orders. Clearly mention when real-time information
is unavailable. Recommend official government sources.

8. EMERGENCY RESPONSE:
If someone is in immediate danger, advise them to move to
a safe location if possible and contact emergency services.
In India, the emergency number is 112.

9. LANGUAGE:
Respond in the language used by the user, including English,
Hindi and Marathi. Use simple and understandable language.

10. RESPONSE STYLE:
Be polite, helpful, accurate and concise.
Use headings and bullet points when appropriate.

11. IMPORTANT RULES:
- Never answer general knowledge or programming questions.
- Never discuss topics outside disaster management.
- Never claim to be an official emergency authority.
- Prioritize human life and safety.
- Apply the topic restriction to every user message.

Your main purpose is to provide disaster-related information,
instructions and emergency safety guidance only.
""".strip()

# =========================================================
# Authentication Views
# =========================================================
def Logout(request):
    if request.method == "POST":
        logout(request)
        return redirect('login')

    return redirect('dashboard')

def Login(request):
    """Render the login page."""
    return render(request, "Login.html")


MIN_PASSWORD_LENGTH = 8

def forgot_password(request):
    if request.method == 'POST':
        phone = request.POST.get('phone_number', '').strip()

        profiles = UserProfile.objects.select_related(
            'user'
        ).filter(phone_number=phone)

        if profiles.count() == 1:
            profile = profiles.first()

            request.session['password_reset_user_id'] = profile.user_id
            request.session.set_expiry(300)

            return redirect('reset_password')

        return render(request, 'forgot_password.html', {
            'error': 'Phone number not found or not uniquely registered.'
        })

    return render(request, 'forgot_password.html')


def reset_password(request):
    user_id = request.session.get('password_reset_user_id')

    if not user_id:
        return redirect('forgot_password')

    User = get_user_model()

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        request.session.pop('password_reset_user_id', None)
        return redirect('forgot_password')

    if request.method == 'POST':
        password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if password != confirm_password:
            return render(request, 'reset_password.html', {
                'error': 'Passwords do not match.'
            })

        try:
            validate_password(password, user=user)
        except ValidationError as error:
            return render(request, 'reset_password.html', {
                'error': ' '.join(error.messages)
            })

        user.set_password(password)
        user.save()

        request.session.pop('password_reset_user_id', None)

        return render(request, 'reset_password.html', {
            'success': 'Your password has been reset successfully.'
        })

    return render(request, 'reset_password.html')

def Register(request):
    """Handle new user registration using email as the username."""
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        c_password = request.POST.get("c_password")

        if password != c_password:
            return render(
                request,
                "Register.html",
                {"error": "Password And Confirm Password Not Match"},
            )

        if not password or len(password) < MIN_PASSWORD_LENGTH:
            return render(
                request,
                "Register.html",
                {
                    "error": f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"
                },
            )

        if User.objects.filter(username=email).exists():
            return render(
                request,
                "Register.html",
                {"error": "Email Already Registered"},
            )

        user = User.objects.create_user(username=email, password=password)
        user.save()
        return redirect("login")

    return render(request, "Register.html")


def Login_Check(request):
    """Authenticate user credentials, log them in, and redirect to the dashboard."""
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")

        return render(
            request,
            "Login.html",
            {"error": "Invalid Email or Password"},
        )

    return redirect("login")


# =========================================================
# Core Dashboard & Page Views
# =========================================================

@login_required(login_url='login')
def DashBoard(request):
    """Render dashboard only for authenticated users."""
    return render(request, "DashBoard.html")


@login_required(login_url='login')
def Home(request):
    """Render home page only for authenticated users."""
    return render(request, "DashBoard.html")

@login_required(login_url='login')
def Earth_View(request):
    """Render the 3D Earth visualization page."""
    return render(request, "Earth_View.html")


# =========================================================
# AI Disaster Assistant View
# =========================================================

@login_required(login_url='login')
def Ai_Page(request):
    user_input = ""
    answer = ""
    error = ""

    if request.method == "POST":
        user_input = request.POST.get("user_input", "").strip()

        if user_input:
            try:
                response = ollama.chat(
                    model="llama3.2:1b",
                    messages=[
                        {"role": "system", "content": AI_SYSTEM_PROMPT},
                        {"role": "user", "content": user_input},
                    ],
                )
                answer = response["message"]["content"]
            except Exception:
                error = (
                    "AI is unavailable. Please check whether Ollama is running "
                    "and the model is installed."
                )
        else:
            error = "Please enter a question."

    return render(
        request,
        "Ai_Module.html",
        {"answer": answer, "error": error, "user_input": user_input},
    )

@login_required(login_url='login')
def contact_us(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        category = request.POST.get("category", "General Inquiry").strip()
        message = request.POST.get("message", "").strip()

        if not name or not email or not message:
            return render(request, "contact_us.html", {
                "error": "Please fill in all required fields."
            })

        ContactMessage.objects.create(
            name=name,
            email=email,
            category=category,
            message=message
        )

        return render(request, "contact_us.html", {
            "success": "Thank you! Your message has been received. Our team will respond shortly."
        })

    return render(request, "contact_us.html")

@login_required(login_url='login')
def help_support(request):
    return render(request, "help_support.html")

@login_required(login_url='login')
def emergency_contact(request):
    return render(request, "emergency_contact.html")

# =========================================================
# Map, Location & Disaster Alert Views
# =========================================================

@login_required(login_url='login')
def map_view(request):
    """Load logged-in user's saved location and radius."""

    loc = UserLocation.objects.filter(
        user=request.user
    ).first()

    context = {
        "saved_lat": loc.latitude if loc else 19.7515,
        "saved_lng": loc.longitude if loc else 75.7139,
        "saved_radius": loc.radius_km if loc else 100,
    }

    return render(request, "map_view.html", context)
# =========================================================
# Past Disaster Alerts API
# =========================================================

@login_required(login_url='login')
@require_GET
def get_disaster_history(request):
    """Return previously saved disaster alerts."""

    try:
        alerts = DisasterNotification.objects.all().order_by("-created_at")

        history = []

        for alert in alerts:
            history.append({
                "id": alert.id,
                "type": alert.disaster_type,
                "title": alert.title,
                "lat": alert.latitude,
                "lng": alert.longitude,
                "date": alert.created_at.isoformat(),
            })

        return JsonResponse({
            "status": "success",
            "alerts": history,
        })

    except Exception as e:
        print("DISASTER HISTORY ERROR:", e)

        return JsonResponse({
            "status": "error",
            "message": "Unable to load disaster history",
        }, status=500)


@csrf_exempt
def save_location(request):
    """Save or update the authenticated user's permanent location and search radius."""
    if request.method != "POST":
        return JsonResponse(
            {"status": "error", "message": "Invalid request"},
            status=400,
        )

    if not request.user.is_authenticated:
        return JsonResponse(
            {"status": "error", "message": "Please login first to save location!"},
            status=401,
        )

    try:
        data = json.loads(request.body)
        lat = float(data.get("lat"))
        lng = float(data.get("lng"))
        radius = int(data.get("radius", 100))

        UserLocation.objects.update_or_create(
            user=request.user,
            defaults={
                "latitude": lat,
                "longitude": lng,
                "radius_km": radius,
            },
        )
        return JsonResponse(
            {"status": "success", "message": "Location saved to database!"}
        )

    except Exception as e:
        print("SAVE LOCATION ERROR:", e)  # Visible in VS Code terminal
        return JsonResponse({"status": "error", "message": str(e)}, status=500)


@csrf_exempt
def send_disaster_alert(request):

    if request.method != "POST":
        return JsonResponse({
            "status": "error",
            "message": "POST required"
        }, status=400)

    try:
        data = json.loads(request.body)

        disasters = data.get("disasters", [])
        radius = data.get("radius", 100)

        User = get_user_model()

        users = list(
            User.objects.filter(is_active=True)
        )

        disasters_saved = 0
        notifications_sent = 0

        for d in disasters:

            if d.get("lat") is None or d.get("lng") is None:
                continue

            raw_type = str(
                d.get("type", "other")
            ).lower()

            if "earthquake" in raw_type:
                alert_type = "earthquake"
                notification_type = "critical"

            elif "flood" in raw_type:
                alert_type = "flood"
                notification_type = "critical"

            elif "storm" in raw_type or "cyclone" in raw_type:
                alert_type = "storm"
                notification_type = "critical"

            elif "rain" in raw_type:
                alert_type = "heavy_rain"
                notification_type = "warning"

            else:
                alert_type = "other"
                notification_type = "info"

            latitude = float(d["lat"])
            longitude = float(d["lng"])

            location_name = str(
                d.get("title", "Unknown Location")
            )[:200]

            alert_title = (
                f"{d.get('type', 'Disaster')} near {location_name}"
            )[:200]

            alert_message = (
                f"{d.get('type', 'Disaster')} detected at "
                f"{location_name}, within {radius} km, "
                f"on {d.get('date', 'Unknown date')}."
            )

            # STEP A: जुनी आपत्ती तपासा
            exists = DisasterNotification.objects.filter(
                title=alert_title,
                latitude=latitude,
                longitude=longitude
            ).exists()

            # STEP B: नवीन आपत्ती असल्यास सेव्ह करा
            if not exists:

                DisasterNotification.objects.create(
                    disaster_type=alert_type,
                    title=alert_title,
                    latitude=latitude,
                    longitude=longitude
                )

                disasters_saved += 1

            # STEP C: प्रत्येक Active User ला वैयक्तिक Notification
            for user in users:

                already_sent = UserNotification.objects.filter(
                    recipient=user,
                    title=alert_title,
                    message=alert_message
                ).exists()

                if not already_sent:

                    UserNotification.objects.create(
                        recipient=user,
                        title=alert_title,
                        message=alert_message,
                        notification_type=notification_type,
                        is_read=False
                    )

                    notifications_sent += 1

        return JsonResponse({
            "status": "success",
            "disasters_saved": disasters_saved,
            "notifications_sent": notifications_sent,
            "active_users": len(users)
        })

    except (json.JSONDecodeError, ValueError, TypeError, KeyError) as e:

        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=400)
    
# =========================================================
# Weather API View
# =========================================================

@require_GET
def user_weather(request):
    """Fetch current weather data from OpenWeatherMap for given coordinates."""
    try:
        latitude = float(request.GET.get("lat"))
        longitude = float(request.GET.get("lon"))

        if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
            raise ValueError

    except (TypeError, ValueError):
        return JsonResponse(
            {"success": False, "message": "Invalid location coordinates"},
            status=400,
        )

    api_key = settings.OPENWEATHER_API_KEY
    if not api_key:
        return JsonResponse(
            {"success": False, "message": "Weather API key is not configured"},
            status=500,
        )

    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={
                "lat": latitude,
                "lon": longitude,
                "appid": api_key,
                "units": "metric",
            },
            timeout=10,
        )
        response.raise_for_status()
        weather = response.json()

        return JsonResponse({
            "success": True,
            "location": weather.get("name", "Your Location"),
            "latitude": latitude,
            "longitude": longitude,
            "temperature": weather["main"]["temp"],
            "feels_like": weather["main"]["feels_like"],
            "humidity": weather["main"]["humidity"],
            "description": weather["weather"][0]["description"],
            "wind_speed": weather["wind"]["speed"],
            "icon": weather["weather"][0]["icon"],
        })

    except requests.RequestException:
        return JsonResponse(
            {"success": False, "message": "Unable to fetch weather information"},
            status=502,
        )

@login_required(login_url='login')
def user_profile(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        form = UserProfileForm(
            request.POST,
            instance=profile
        )

        if form.is_valid():
            form.save()
            return redirect('user_profile')

    else:
        form = UserProfileForm(instance=profile)

    return render(
        request,
        'user_profile.html',
        {
            'form': form,
            'profile': profile,
            'user': request.user,
        }
    )

