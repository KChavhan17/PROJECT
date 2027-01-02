from django.shortcuts import render

# Create your views here.
import json
import logging
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from .ai import get_reply
from .models import Message


def session_id(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def home(request):
    messages = Message.objects.filter(session_key=session_id(request))
    return render(request, "chatbot/index.html", {"chat": messages})


@require_POST
def chat(request):
    try:
        text = json.loads(request.body).get("message", "").strip()
    except (ValueError, AttributeError):
        return JsonResponse({"error": "Invalid request"}, status=400)
    if not text or len(text) > 2000:
        return JsonResponse({"error": "Enter 1 to 2000 characters"}, status=400)
    sid = session_id(request)
    old = list(Message.objects.filter(session_key=sid).order_by("-id")[:10])[::-1]
    while old and old[0].role == "model":
        old = old[1:]
    question = Message(session_key=sid, role="user", text=text)
    try:
        reply = get_reply(old + [question])
    except Exception:
        logging.exception("AI request failed")
        return JsonResponse({"error": "AI service error. See terminal."}, status=502)
    question.save()
    Message.objects.create(session_key=sid, role="model", text=reply)
    return JsonResponse({"reply": reply})


@require_POST
def clear(request):
    Message.objects.filter(session_key=session_id(request)).delete()
    return JsonResponse({"ok": True})