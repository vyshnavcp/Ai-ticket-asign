from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from datetime import datetime
from django.shortcuts import redirect, render
from django.core.files.storage import FileSystemStorage
from django.http import HttpResponse
from myapp.models import * 
from django.contrib.auth.models import User,Group
from django.contrib.auth import authenticate,login
from myapp.models import *
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from .models import Ticket

from django.shortcuts import ( render, redirect, get_object_or_404)

from .models import Ticket, Staff
import imaplib
import email
from email.header import decode_header
from django.conf import settings
from django.core.paginator import Paginator
import json
import requests
# Create your views here.



@login_required
def dashboard(request):

    if not request.user.is_superuser:
        return redirect("staff_tickets")

    context = {
        "total": Ticket.objects.count(),
        "unassigned": Ticket.objects.filter(status="unassigned").count(),
        "assigned": Ticket.objects.filter(status="assigned").count(),
        "closed": Ticket.objects.filter(status="closed").count(),
    }

    return render(
        request,
        "dashboard.html",
        context
    )

def login_view(request):
    if request.method == "POST":

        username_or_email = request.POST.get("username")
        password = request.POST.get("password")

        # Check if input is an email
        try:
            user_obj = User.objects.get(email=username_or_email)
            username = user_obj.username
        except User.DoesNotExist:
            username = username_or_email

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:
            login(request, user)

            if user.is_superuser:
                return redirect("dashboard")

            return redirect("staff_tickets")

        return render(
            request,
            "login.html",
            {
                "error": "Invalid Username, Email or Password"
            }
        )

    return render(request, "login.html")

def logout_view(request):

    logout(request)

    return redirect("login")





def add_staff(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        Staff.objects.create(
            auth_user=user
        )

        return redirect("staff_list")

    return render(
        request,
        "add_staff.html"
    )

def staff_list(request):

    staffs = Staff.objects.select_related(
        "auth_user"
    ).all()

    return render(
        request,
        "staff_list.html",
        {
            "staffs": staffs
        }
    )

        
          
   

def inbox(request):

    if request.method == "POST" and request.POST.get("fetch") == "1":

        try:

            mail_conn = imaplib.IMAP4_SSL(
                "imap.gmail.com"
            )

            mail_conn.login(
                settings.EMAIL_HOST_USER,
                settings.EMAIL_HOST_PASSWORD
            )

            mail_conn.select("INBOX")

            status, messages = mail_conn.search(
                None,
                "ALL"
            )

            email_ids = messages[0].split()

            for mail_id in reversed(email_ids):

                status, msg_data = mail_conn.fetch(
                    mail_id,
                    "(RFC822)"
                )

                for response_part in msg_data:

                    if not isinstance(
                        response_part,
                        tuple
                    ):
                        continue

                    msg = email.message_from_bytes(
                        response_part[1]
                    )

                    subject = msg.get(
                        "Subject",
                        ""
                    )

                    sender = msg.get(
                        "From",
                        ""
                    )

                    date = msg.get(
                        "Date",
                        ""
                    )

                    decoded_subject = decode_header(
                        subject
                    )[0][0]

                    if isinstance(
                        decoded_subject,
                        bytes
                    ):

                        subject = decoded_subject.decode(
                            "utf-8",
                            errors="ignore"
                        )

                    else:
                        subject = decoded_subject

                    body = ""

                    if msg.is_multipart():

                        for part in msg.walk():

                            if (
                                part.get_content_type()
                                == "text/plain"
                            ):

                                try:

                                    body = (
                                        part.get_payload(
                                            decode=True
                                        )
                                        .decode(
                                            errors="ignore"
                                        )
                                    )

                                    break

                                except:
                                    pass

                    else:

                        try:

                            body = (
                                msg.get_payload(
                                    decode=True
                                )
                                .decode(
                                    errors="ignore"
                                )
                            )

                        except:
                            pass

                    Ticket.objects.get_or_create(
                        mail_id=mail_id.decode(),
                        defaults={
                            "subject": subject,
                            "sender": sender,
                            "date": date,
                            "body": body,
                        }
                    )

            mail_conn.logout()

        except Exception as e:

            tickets = Ticket.objects.order_by(
                "-id"
            )

            paginator = Paginator(
                tickets,
                20
            )

            page_number = request.GET.get(
                "page"
            )

            page_obj = paginator.get_page(
                page_number
            )

            return render(
                request,
                "inbox.html",
                {
                    "page_obj": page_obj,
                    "error": str(e),
                }
            )

    tickets = Ticket.objects.order_by(
        "id"
    )

    paginator = Paginator(
        tickets,
        20
    )

    page_number = request.GET.get(
        "page"
    )

    page_obj = paginator.get_page(
        page_number
    )

    return render(
        request,
        "inbox.html",
        {
            "page_obj": page_obj
        }
    )

def email_detail(request, mail_id):
    ticket = get_object_or_404(Ticket, mail_id=mail_id)
    staff = Staff.objects.select_related("auth_user").all()

    # Run AI analysis if not done yet
    if not ticket.summary:
        try:
            prompt = f"""Analyze this email and return ONLY a JSON object, no explanation, no markdown.

Subject: {ticket.subject}
From: {ticket.sender}
Body: {ticket.body[:1500]}

Return exactly this format:
{{
  "summary": "2-3 sentence summary",
  "category": "one of: Billing, Technical, General, Complaint, Request",
  "sentiment": "one of: Positive, Neutral, Negative",
  "suggested_reply": "a professional reply draft"
}}"""

            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "qwen2.5:1.5b",
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )

            result = response.json().get("response", "")

            # Extract JSON from response
            start = result.find("{")
            end = result.rfind("}") + 1
            if start != -1 and end != 0:
                data = json.loads(result[start:end])
                ticket.summary = data.get("summary", "")
                ticket.category = data.get("category", "")
                ticket.sentiment = data.get("sentiment", "")
                ticket.suggested_reply = data.get("suggested_reply", "")
                ticket.save()

        except Exception as e:
            print(f"Ollama error: {e}")

    return render(request, "email_detail.html", {
        "ticket": ticket,
        "staff": staff
    })

def ticket_list(request):
    tickets = Ticket.objects.order_by( "created_at")
    return render(
        request,
        "ticket_list.html",
        {
            "tickets": tickets
        }
    )


def assign_ticket(request, ticket_id):
    ticket = get_object_or_404( Ticket, id=ticket_id )

    if request.method == "POST":
        staff_id = request.POST.get(  "staff_id" )
        if staff_id:
            ticket.assigned_to_id = staff_id
            ticket.status = "assigned"
            ticket.save()
    return redirect(
        "email_detail",
        mail_id=ticket.mail_id
    )


def close_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    ticket.status = "closed"
    ticket.save()
    return redirect(
        "email_detail",
        mail_id=ticket.mail_id
    )

@login_required
def staff_tickets(request):

    staff = Staff.objects.get(
        auth_user=request.user
    )

    tickets = Ticket.objects.filter(
        assigned_to=staff
    ).order_by("-id")

    return render(
        request,
        "staff_tickets.html",
        {
            "tickets": tickets
        }
    )
    
@login_required
def staff_ticket_detail(request, ticket_id):
    staff = Staff.objects.get(auth_user=request.user)
    ticket = get_object_or_404(Ticket, id=ticket_id, assigned_to=staff)
    return render(request, "staff_ticket_detail.html", {"ticket": ticket})

@login_required
def staff_close_ticket(request, ticket_id):
    staff = Staff.objects.get(auth_user=request.user)
    ticket = get_object_or_404(Ticket, id=ticket_id, assigned_to=staff)
    ticket.status = "closed"
    ticket.save()
    return redirect("staff_tickets")