from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Note
import json
import requests

GROQ_API_KEY = "your-groq-api-key-here"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

@login_required
def dashboard(request):
    query = request.GET.get('q', '')
    notes = Note.objects.filter(user=request.user)
    if query:
        notes = notes.filter(title__icontains=query) | \
                notes.filter(content__icontains=query)
    return render(request, 'notes/dashboard.html',
                  {'notes': notes, 'query': query})

@login_required
def create_note(request):
    if request.method == 'POST':
        title   = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        if title and content:
            Note.objects.create(user=request.user,
                                title=title, content=content)
            return redirect('dashboard')
    return render(request, 'notes/create_note.html')

@login_required
def view_note(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    return render(request, 'notes/view_note.html', {'note': note})

@login_required
def edit_note(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    if request.method == 'POST':
        note.title   = request.POST.get('title', '').strip()
        note.content = request.POST.get('content', '').strip()
        if note.title and note.content:
            note.save()
            return redirect('view_note', pk=pk)
    return render(request, 'notes/edit_note.html', {'note': note})

@login_required
def delete_note(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    if request.method == 'POST':
        note.delete()
        return redirect('dashboard')
    return render(request, 'notes/delete_note.html', {'note': note})

@login_required
def generate_note(request):
    if request.method == 'POST':
        try:
            data    = json.loads(request.body)
            topic   = data.get('topic', '')
            action  = data.get('action', 'generate')
            content = data.get('content', '')

            if action == 'generate':
                prompt = f"Write a well-structured note about: {topic}. Include key points, explanations, and examples. Keep it clear and useful."
            else:
                prompt = f"Improve this note, make it clearer and better structured:\n\n{content}"

            payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 1024,
                "temperature": 0.7
            }

            response = requests.post(
                GROQ_URL,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {GROQ_API_KEY}"
                }
            )

            if response.status_code == 200:
                result = response.json()
                text = result['choices'][0]['message']['content']
                return JsonResponse({'text': text})
            else:
                return JsonResponse({'error': response.text}, status=500)

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)