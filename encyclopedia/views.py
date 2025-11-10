import random

import markdown2
from django import forms
from django.http import HttpResponseBadRequest
from django.shortcuts import render, redirect

from . import util


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })


def render_entry(request, entry):
    markdown_entry = util.get_entry(entry)
    if markdown_entry:
        html_output = markdown2.markdown(markdown_entry)
        return render(request, "encyclopedia/entry.html", {
            "body_content": html_output,
            "title": entry
        })
    else:
        return render(request, "encyclopedia/not_found.html", {
            "body_content": "Page " + entry + " not found!",
            "title": entry
        })


def search_entry(request):
    if request.method == 'GET':
        query = request.GET.get('q', '').strip()

        if query:
            entries = util.list_entries()
            matched_entries = []

            for entry in entries:
                if query.lower() == entry.lower():
                    markdown_entry = util.get_entry(entry)
                    html_output = markdown2.markdown(markdown_entry)
                    return render(request, "encyclopedia/entry.html", {
                        "body_content": html_output,
                        "title": entry
                    })
                elif query.lower() in entry.lower():
                    matched_entries.append(entry)

            return render(request, "encyclopedia/search_entry.html", {
                "entries": matched_entries,
                "query": query
            })
        else:
            return render(request, "encyclopedia/search_entry.html", {
                "entries": [],
                "query": query
            })
    else:
        return HttpResponseBadRequest("Invalid request")


class CreateForm(forms.Form):
    create_title = forms.CharField(label="Title")
    create_text = forms.CharField(widget=forms.Textarea, label="Body")


def create_entry(request):
    if request.method == 'POST':
        form = CreateForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["create_title"]
            body = form.cleaned_data["create_text"]

            if title.lower() in (entry.lower() for entry in util.list_entries()):
                form.add_error("create_title", "An entry with this title already exists!")
                return render(request, "encyclopedia/create_entry.html", {
                    "form": form
                })

            util.save_entry(title, body)
            return redirect('title', entry=title)
    else:
        form = CreateForm()

    return render(request, 'encyclopedia/create_entry.html', {'form': form})


class EditForm(forms.Form):
    edit_text = forms.CharField(widget=forms.Textarea, label="Body")


def edit_entry(request, entry):
    existing_entry = util.get_entry(entry)

    if request.method == 'POST':
        form = EditForm(request.POST)
        if form.is_valid():
            body = form.cleaned_data["edit_text"]
            util.save_entry(entry, body)
            return redirect('title', entry=entry)

    else:
        form = EditForm(initial={"edit_title": entry, "edit_text": existing_entry})

    return render(request, "encyclopedia/edit_entry.html", {
        "form": form,
        "entry": entry
    })


def random_entry(request):
    random_name = random.choice(util.list_entries())
    return redirect('title', entry=random_name)
